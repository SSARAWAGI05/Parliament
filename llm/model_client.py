"""
LLM Model Client

Handles communication with remote LLM endpoints.

Features:
- Sticky endpoint support (endpoint passed from orchestrator)
- Stabilized retry loop
- Meta filtering
- Low quality filtering
- Network failure safety
- JSON failure safety
- Clean fallback
"""

import requests
import re
import time

from config.settings import (
    DEFAULT_TEMPERATURE,
    BANNED_META_KEYWORDS
)

###############################################################
# META DETECTION
###############################################################

BANNED_PATTERNS = [
    r"^\s*-{3,}\s*$",
    r"\*\*Final (Speech|Output)\*\*",
    r"Final Speech",
    r"Final Output",
    r"Word Count:",
    r"Total Words",
    r"End of Speech",
    r"\*Done\*"
]

ENDPOINT_ERROR_PATTERNS = [
    r"out of memory",
    r"cuda.*memory",
    r"cuda error",
    r"runtimeerror",
    r"traceback",
    r"internal server error",
    r"failed to allocate",
    r"oom",
    r"model loading",
    r"exception:"
]

PROMPT_TOKEN_GUARD = 3000
PROMPT_TARGET_TOKENS = 2400

def contains_meta(text):

    if not text:
        return False

    lower = text.lower()

    for kw in BANNED_META_KEYWORDS:
        if kw in lower:
            return True

    for pattern in BANNED_PATTERNS:
        try:
            if re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE):
                return True
        except:
            pass

    return False


###############################################################
# CLEAN META
###############################################################

def clean_meta_lines(text):

    if not text:
        return ""

    cleaned = []

    for line in text.splitlines():

        lower = line.lower()

        if any(k in lower for k in BANNED_META_KEYWORDS):
            continue

        if re.search(r"^\s*[\*\-]{2,}\s*$", line):
            continue

        cleaned.append(line)

    return "\n".join(cleaned).strip()


def looks_like_endpoint_error(text):

    if not text:
        return False

    lower = text.lower()

    for pattern in ENDPOINT_ERROR_PATTERNS:
        try:
            if re.search(pattern, lower, flags=re.IGNORECASE):
                return True
        except:
            pass

    return False


###############################################################
# RAW MODEL CALL
###############################################################

POLL_INTERVAL_SECONDS = 2
POLL_TIMEOUT_SECONDS = 300


def _derive_base_url(endpoint):
    """Derive the base URL from a /generate endpoint URL."""
    if endpoint.endswith("/generate"):
        return endpoint[: -len("/generate")]
    return endpoint.rstrip("/")


def _send_request(prompt, temperature, endpoint):

    base_url = _derive_base_url(endpoint)

    # ── Step 1: Submit job via POST /generate ──────────────────
    try:
        response = requests.post(
            endpoint,
            json={
                "prompt": prompt,
                "temperature": temperature
            },
            timeout=60
        )

        if not response.ok:
            body = (response.text or "").strip()
            if looks_like_endpoint_error(body):
                print(f"⚠ Endpoint generation error ({endpoint}): {body[:200]}")
                return ""
            response.raise_for_status()

        try:
            data = response.json()
        except Exception:
            raw_text = (response.text or "").strip()
            if looks_like_endpoint_error(raw_text):
                print(f"⚠ Endpoint generation error ({endpoint}): {raw_text[:200]}")
                return ""
            print("⚠ Invalid JSON from endpoint:", endpoint)
            return ""

        job_id = data.get("job_id")
        if not job_id:
            # Fallback: if server still returns old-style direct response
            candidate = (
                data.get("response", "")
                or data.get("error", "")
                or data.get("message", "")
            ).strip()
            if looks_like_endpoint_error(candidate):
                print(f"⚠ Endpoint generation error ({endpoint}): {candidate[:200]}")
                return ""
            return candidate

    except Exception as e:
        print(f"⚠ Network failure ({endpoint}):", e)
        return ""

    # ── Step 2: Poll GET /result/{job_id} until ready ─────────
    result_url = f"{base_url}/result/{job_id}"
    deadline = time.time() + POLL_TIMEOUT_SECONDS

    while time.time() < deadline:
        time.sleep(POLL_INTERVAL_SECONDS)

        try:
            poll_resp = requests.get(result_url, timeout=30)

            if not poll_resp.ok:
                body = (poll_resp.text or "").strip()
                if looks_like_endpoint_error(body):
                    print(f"⚠ Poll error ({result_url}): {body[:200]}")
                    return ""
                poll_resp.raise_for_status()

            try:
                poll_data = poll_resp.json()
            except Exception:
                raw_text = (poll_resp.text or "").strip()
                if looks_like_endpoint_error(raw_text):
                    print(f"⚠ Poll error ({result_url}): {raw_text[:200]}")
                    return ""
                print("⚠ Invalid JSON while polling:", result_url)
                continue

            candidate = (
                poll_data.get("response", "")
                or poll_data.get("error", "")
                or poll_data.get("message", "")
            ).strip()

            # Still processing — keep waiting
            if candidate.lower() == "processing":
                continue

            if looks_like_endpoint_error(candidate):
                print(f"⚠ Endpoint generation error ({result_url}): {candidate[:200]}")
                return ""

            return candidate

        except Exception as e:
            print(f"⚠ Poll network failure ({result_url}):", e)
            return ""

    print(f"⚠ Polling timed out after {POLL_TIMEOUT_SECONDS}s for job {job_id} ({endpoint})")
    return ""


###############################################################
# ASK MODEL
###############################################################

def ask_model(prompt, endpoint, temperature=DEFAULT_TEMPERATURE):
    return _send_request(prompt, temperature, endpoint)


def estimate_prompt_tokens(prompt):
    """
    Rough token estimate for remote endpoints when local tokenizer access is unavailable.
    """

    if not prompt:
        return 0
    return max(1, int(len(prompt) / 4))


def prepare_prompt_for_generation(prompt):
    """
    Detect oversized requests before generation and compress high-cost context blocks.
    """

    estimated_tokens = estimate_prompt_tokens(prompt)
    if estimated_tokens <= PROMPT_TOKEN_GUARD:
        return prompt

    print(
        f"⚠ Oversized prompt detected (~{estimated_tokens} tokens). "
        "Compressing context before generation..."
    )

    compressed = _compress_prompt_sections(prompt)
    compressed_tokens = estimate_prompt_tokens(compressed)

    if compressed_tokens > PROMPT_TOKEN_GUARD:
        compressed = _trim_prompt_middle(compressed, target_tokens=PROMPT_TARGET_TOKENS)
        compressed_tokens = estimate_prompt_tokens(compressed)

    print(f"↪ Prompt reduced to ~{compressed_tokens} tokens before sending.")
    return compressed


###############################################################
# QUALITY CHECK
###############################################################

def low_quality(text, min_words=120, min_sentences=3):

    if not text:
        return True

    words = text.split()

    if min_words and len(words) < min_words:
        return True

    sentence_count = len(re.findall(r"[.!?]+", text))

    if min_sentences and sentence_count < min_sentences:
        return True

    return False


###############################################################
# GENERATE WITH STICKY RETRY
###############################################################

def generate_with_retry(
    prompt,
    endpoint,
    temperature=DEFAULT_TEMPERATURE,
    retries=3,
    temp_decay=0.75,
    min_words=120,
    min_sentences=3,
    enforce_quality=True
):

    prompt = prepare_prompt_for_generation(prompt)
    current_temp = temperature
    last_response = ""

    for attempt in range(retries):

        response = ask_model(prompt, endpoint, current_temp)

        if not response:
            current_temp = max(0.2, current_temp * temp_decay)
            time.sleep(0.6)
            continue

        if looks_like_endpoint_error(response):
            current_temp = max(0.2, current_temp * temp_decay)
            time.sleep(0.6)
            continue

        if contains_meta(response):
            print(f"⚠ Meta detected → retrying (same endpoint {endpoint})")
            current_temp = max(0.2, current_temp * temp_decay)
            time.sleep(0.5)
            last_response = response
            continue

        if enforce_quality and low_quality(
            response,
            min_words=min_words,
            min_sentences=min_sentences
        ):
            print(f"⚠ Low quality → retrying (same endpoint {endpoint})")
            current_temp = max(0.2, current_temp * temp_decay)
            time.sleep(0.5)
            last_response = response
            continue

        return response

    print(f"⚠ Retry exhausted → returning cleaned fallback ({endpoint})")
    return clean_meta_lines(last_response)


def _compress_prompt_sections(prompt):
    section_caps = [
        ("Debate history:", 1800),
        ("Debate So Far:", 1800),
        ("Transcript:", 2200),
        ("Earlier transcript to compress:", 2200),
        ("Evidence facts:", 1800),
        ("Evidence:", 1800),
        ("AVAILABLE EVIDENCE", 1800),
        ("Fresh retrieval evidence available to you:", 1600),
        ("Repair Brief:", 900),
        ("Repair brief:", 900),
        ("Verified facts safe to reuse:", 700),
        ("Verified Facts Safe To Reuse:", 700),
        ("Winning-side core takeaways:", 700),
        ("Strong rebuttals worth preserving:", 600),
    ]

    compressed = prompt
    for marker, cap in section_caps:
        compressed = _cap_block_after_marker(compressed, marker, cap)
    compressed = re.sub(r"\n{3,}", "\n\n", compressed)
    return compressed


def _cap_block_after_marker(text, marker, cap_chars):
    index = text.find(marker)
    if index == -1:
        return text

    marker_end = index + len(marker)
    next_heading = _find_next_heading(text, marker_end)
    block_end = next_heading if next_heading != -1 else len(text)
    block = text[marker_end:block_end]

    if len(block) <= cap_chars:
        return text

    keep_head = int(cap_chars * 0.65)
    keep_tail = max(120, cap_chars - keep_head - 80)
    shortened = (
        block[:keep_head].rstrip()
        + "\n...[context compressed for length]...\n"
        + block[-keep_tail:].lstrip()
    )
    return text[:marker_end] + shortened + text[block_end:]


def _find_next_heading(text, start_index):
    heading_pattern = re.compile(
        r"^(?:=== .* ===|[A-Z][A-Za-z0-9 /()'\\-]{0,80}:|[A-Z][A-Z0-9 _()/:-]{4,})\s*$",
        re.MULTILINE
    )
    for match in heading_pattern.finditer(text, pos=start_index):
        if match.start() > start_index:
            return match.start()
    return -1


def _trim_prompt_middle(prompt, target_tokens=PROMPT_TARGET_TOKENS):
    target_chars = target_tokens * 4
    if len(prompt) <= target_chars:
        return prompt

    head_chars = int(target_chars * 0.5)
    tail_chars = int(target_chars * 0.35)
    return (
        prompt[:head_chars].rstrip()
        + "\n\n...[middle context compressed to prevent endpoint OOM]...\n\n"
        + prompt[-tail_chars:].lstrip()
    )


###############################################################
# PUBLIC SAFE GENERATE
###############################################################

def safe_generate(
    prompt,
    endpoint=None,
    temperature=DEFAULT_TEMPERATURE,
    min_words=120,
    min_sentences=3,
    enforce_quality=True
):
    if endpoint is None:
        from config.settings import MODEL_URL
        endpoint = MODEL_URL
    return generate_with_retry(
        prompt,
        endpoint,
        temperature,
        min_words=min_words,
        min_sentences=min_sentences,
        enforce_quality=enforce_quality
    )
