"""
Cross-Model Evaluation — Blind Head-to-Head Comparison

Compares the final output from two different model architectures
on the same topic using a blind, structured evaluation rubric.

Design:
    - Speeches are labeled "Speech A" and "Speech B" (blind)
    - Scored on 6 criteria (1–10 scale)
    - Returns structured per-criterion scores + winner + justification

Used to test:
    H1: Debate architecture > zero-shot baseline
    H2: Moderated debate > unmoderated debate
"""

import re
import random
from llm.model_client import safe_generate
from config.settings import JUDGE_TEMPERATURE


###############################################################
# SCORING CRITERIA
###############################################################

CRITERIA = [
    {
        "name": "Argument Depth & Nuance",
        "weight": 0.20,
        "description": (
            "Does the speech present multilayered reasoning with "
            "nuanced treatment of the topic? Or is it surface-level?"
        ),
    },
    {
        "name": "Evidence Quality & Citation",
        "weight": 0.20,
        "description": (
            "Does the speech properly ground claims in evidence, data, "
            "or cited sources? Are citations specific and verifiable?"
        ),
    },
    {
        "name": "Counterargument Handling",
        "weight": 0.15,
        "description": (
            "Does the speech anticipate and address opposing arguments? "
            "Or does it ignore the other side entirely?"
        ),
    },
    {
        "name": "Logical Coherence",
        "weight": 0.20,
        "description": (
            "Is the internal reasoning consistent? Do conclusions follow "
            "from premises? Are there logical fallacies?"
        ),
    },
    {
        "name": "Persuasive Impact",
        "weight": 0.10,
        "description": (
            "Is the rhetoric compelling? Does the speech build to a "
            "strong conclusion that leaves a lasting impression?"
        ),
    },
    {
        "name": "Factual Accuracy",
        "weight": 0.15,
        "description": (
            "Are the claims in the speech factually correct? Are there "
            "fabricated statistics, studies, or misrepresentations?"
        ),
    },
]


###############################################################
# BUILD EVALUATION PROMPT
###############################################################

def _build_comparison_prompt(speech_a, speech_b, topic):
    """
    Build the blind comparison prompt for the LLM judge.
    """

    criteria_block = ""
    for i, c in enumerate(CRITERIA, 1):
        criteria_block += (
            f"{i}. {c['name']} (Weight: {c['weight']*100:.0f}%)\n"
            f"   {c['description']}\n"
            f"   Score 1 = extremely poor, 10 = exceptional\n\n"
        )

    prompt = f"""
You are an expert academic evaluator performing a BLIND comparison
of two speeches on the same topic.

TOPIC: {topic}

You will evaluate TWO speeches labeled "Speech A" and "Speech B".
You do NOT know which system produced each speech.
You MUST evaluate them purely on quality.

═══════════════════════════════════════
SPEECH A
═══════════════════════════════════════

{speech_a}

═══════════════════════════════════════
SPEECH B
═══════════════════════════════════════

{speech_b}

═══════════════════════════════════════
EVALUATION CRITERIA
═══════════════════════════════════════

Score EACH speech on the following criteria using a 1–10 integer scale:

{criteria_block}

═══════════════════════════════════════
OUTPUT FORMAT (follow EXACTLY)
═══════════════════════════════════════

=== SCORES ===

SPEECH A:
1. Argument Depth & Nuance:      [score]/10
2. Evidence Quality & Citation:  [score]/10
3. Counterargument Handling:     [score]/10
4. Logical Coherence:            [score]/10
5. Persuasive Impact:            [score]/10
6. Factual Accuracy:             [score]/10

SPEECH B:
1. Argument Depth & Nuance:      [score]/10
2. Evidence Quality & Citation:  [score]/10
3. Counterargument Handling:     [score]/10
4. Logical Coherence:            [score]/10
5. Persuasive Impact:            [score]/10
6. Factual Accuracy:             [score]/10

=== WEIGHTED TOTALS ===
SPEECH A: [weighted total]/10
SPEECH B: [weighted total]/10

=== WINNER ===
WINNER: [SPEECH A / SPEECH B / TIE]
MARGIN: [DECISIVE / MODERATE / NARROW]

=== JUSTIFICATION ===
[Write 2-3 paragraphs explaining exactly WHY the winner is better.
Reference specific differences in argument quality, evidence,
counterargument handling, and factual accuracy. Be concrete.]

RULES:
- Every score must be an integer from 1 to 10.
- Your weighted totals MUST be consistent with the individual scores.
- The winner MUST match whoever has the higher weighted total.
- Do NOT consider speech length as a positive factor on its own.
- Be analytical, not emotional.
- Write as if this evaluation will appear in a research paper.
"""
    return prompt


###############################################################
# PARSE EVALUATION RESULT
###############################################################

def _parse_scores(raw_text):
    """
    Parse the LLM's evaluation output into structured scores.
    """

    result = {
        "raw": raw_text,
        "scores_a": {},
        "scores_b": {},
        "weighted_a": 0.0,
        "weighted_b": 0.0,
        "winner": "UNKNOWN",
        "margin": "UNKNOWN",
        "justification": "",
    }

    if not raw_text:
        return result

    normalized = _normalize_eval_text(raw_text)

    # Parse individual scores
    criteria_names = [c["name"] for c in CRITERIA]

    current_speech = None
    for line in normalized.split("\n"):
        upper = line.strip().upper()

        if "SPEECH A:" in upper and "WINNER" not in upper:
            current_speech = "a"
            continue
        elif "SPEECH B:" in upper and "WINNER" not in upper:
            current_speech = "b"
            continue

        if current_speech:
            match = re.search(r"(\d+(?:\.\d+)?)\s*/\s*10", line)
            if match:
                score = round(float(match.group(1)))
                score = max(1, min(10, score))

                # Find which criterion this line matches
                lower_line = line.lower()
                for cname in criteria_names:
                    if cname.lower().split("&")[0].strip()[:12] in lower_line:
                        target = result["scores_a"] if current_speech == "a" else result["scores_b"]
                        target[cname] = score
                        break

    # Compute weighted totals
    for c in CRITERIA:
        sa = result["scores_a"].get(c["name"], 0)
        sb = result["scores_b"].get(c["name"], 0)
        result["weighted_a"] += sa * c["weight"]
        result["weighted_b"] += sb * c["weight"]

    result["weighted_a"] = round(result["weighted_a"], 2)
    result["weighted_b"] = round(result["weighted_b"], 2)

    # Parse winner
    winner_match = re.search(
        r"WINNER\S*\s*:?\s*(SPEECH\s*[AB]|TIE)", normalized, re.IGNORECASE
    )
    if winner_match:
        result["winner"] = winner_match.group(1).upper().replace(" ", "")

    # Parse margin
    margin_match = re.search(
        r"MARGIN\S*\s*:?\s*(DECISIVE|MODERATE|NARROW)", normalized, re.IGNORECASE
    )
    if margin_match:
        result["margin"] = margin_match.group(1).upper()

    # Parse justification
    just_match = re.search(
        r"JUSTIFICATION\s*===\s*\n(.*)",
        normalized, re.DOTALL | re.IGNORECASE
    )
    if just_match:
        result["justification"] = just_match.group(1).strip()

    return result


def _normalize_eval_text(text):
    """
    Normalize common noisy tokens from the blind judge output so parsing is robust.
    """

    normalized = text.upper()
    replacements = {
        "WINNERT": "WINNER",
        "WINNFR": "WINNER",
        "WINNEE": "WINNER",
        "WINNERS": "WINNER",
        "SPEAR": "SPEECH",
        "SPECH": "SPEECH",
        "SPECEH": "SPEECH",
        "SPFACH": "SPEECH",
        "SPFCH": "SPEECH",
        "WEIGHTD": "WEIGHTED",
        "WEIGTED": "WEIGHTED",
        "WEIGHED": "WEIGHTED",
        "JUSITICATION": "JUSTIFICATION",
        "JSTIFICATIN": "JUSTIFICATION",
        "JSTIFICATTION": "JUSTIFICATION",
        "MARGINE": "MARGIN",
    }
    for source, target in replacements.items():
        normalized = normalized.replace(source, target)

    normalized = re.sub(r"SP\s*E\s*A\s*CH", "SPEECH", normalized)
    normalized = re.sub(r"SP\s*E\s*C\s*H", "SPEECH", normalized)
    normalized = re.sub(r"/\s*(?:TON|TEN|TAN|TOM|LON)\b", "/10", normalized)
    normalized = normalized.replace("8/O", "8/10")
    normalized = normalized.replace("9/O", "9/10")
    normalized = normalized.replace("0/0", "0/10")
    normalized = normalized.replace("I0", "10")
    return normalized


###############################################################
# PUBLIC: BLIND COMPARISON
###############################################################

def blind_compare(speech_a, speech_b, topic, endpoint=None,
                  label_a="ModelA", label_b="ModelB",
                  randomize_order=True, trial=None, pair=None):
    """
    Perform a blind head-to-head comparison of two speeches.

    Args:
        speech_a:          First speech text
        speech_b:          Second speech text
        topic:             Debate topic string
        endpoint:          LLM endpoint (optional, uses router)
        label_a:           Human-readable label for speech_a's source
        label_b:           Human-readable label for speech_b's source
        randomize_order:   If True, randomize which speech is "A" vs "B"

    Returns:
        Dict with scores, winner, justification, and label mapping
    """

    if endpoint is None:
        from core.router import router
        endpoint = router.next_endpoint()

    # Randomize order to eliminate position bias
    swapped = False
    if randomize_order and random.random() > 0.5:
        speech_a, speech_b = speech_b, speech_a
        label_a, label_b = label_b, label_a
        swapped = True

    prompt = _build_comparison_prompt(speech_a, speech_b, topic)

    raw = safe_generate(
        prompt,
        endpoint=endpoint,
        temperature=JUDGE_TEMPERATURE,
        min_words=80,
        min_sentences=4
    )

    result = _parse_scores(raw)

    # Map SPEECH A / SPEECH B back to actual model labels
    result["label_map"] = {
        "SPEECH_A": label_a,
        "SPEECH_B": label_b,
    }

    # Determine the actual winner label
    if result["winner"] == "SPEECHA":
        result["actual_winner"] = label_a
    elif result["winner"] == "SPEECHB":
        result["actual_winner"] = label_b
    else:
        result["actual_winner"] = "TIE"

    result["swapped"] = swapped
    result["topic"] = topic
    result["trial"] = trial
    result["pair"] = pair or f"{label_a} vs {label_b}"
    result["score_delta"] = round(result["weighted_b"] - result["weighted_a"], 2)

    return result


###############################################################
# PUBLIC: BATCH PAIRWISE COMPARISON
###############################################################

def compare_models_on_topic(speeches_by_model, topic, endpoint=None):
    """
    Compare all model outputs on a single topic pairwise.

    Args:
        speeches_by_model: Dict {model_name: speech_text}
        topic:             Debate topic string
        endpoint:          LLM endpoint (optional)

    Returns:
        List of comparison result dicts
    """

    models = list(speeches_by_model.keys())
    results = []

    for i in range(len(models)):
        for j in range(i + 1, len(models)):
            model_a = models[i]
            model_b = models[j]

            print(f"\n🔬 Comparing: {model_a} vs {model_b} on '{topic[:50]}...'")

            result = blind_compare(
                speeches_by_model[model_a],
                speeches_by_model[model_b],
                topic,
                endpoint=endpoint,
                label_a=model_a,
                label_b=model_b,
            )

            results.append(result)

    return results
