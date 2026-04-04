"""
Text Summarizer Utility

Used to compress long debate transcripts so that
LLM context limits are not exceeded.
"""

from llm.model_client import safe_generate
from config.settings import (
    SUMMARY_MAX_WORDS,
    SUMMARY_TEMPERATURE
)


###############################################################
# BUILD SUMMARY PROMPT
###############################################################

def build_summary_prompt(text, max_words):
    """
    Construct the prompt used to summarize debate history.
    """

    prompt = f"""
Summarize the following debate transcript.

Rules:

- Keep key arguments from both sides.
- Preserve all factual claims and numerical values.
- Do NOT introduce new information.
- Remove repetition and rhetorical filler.
- Maintain neutrality between sides.
- Limit the summary to approximately {max_words} words.

Debate Transcript:
{text}

Return only the summarized text.
"""

    return prompt


###############################################################
# SUMMARIZE TEXT
###############################################################

def summarize_text(text, max_words=SUMMARY_MAX_WORDS):
    """
    Generate a summarized version of the provided text.
    """

    if not text:
        return ""

    prompt = build_summary_prompt(text, max_words)

    try:

        summary = safe_generate(
            prompt,
            temperature=SUMMARY_TEMPERATURE,
            min_words=120,
            min_sentences=2
        )

        return summary.strip()

    except Exception as e:

        print("⚠ Summarization failed:", e)

        return text


###############################################################
# SAFE SUMMARY
###############################################################

def safe_summarize(text, trigger_length):
    """
    Summarize text only if it exceeds a specified length.
    """

    if not text:
        return ""

    if len(text) < trigger_length:
        return text

    return summarize_text(text)


###############################################################
# MULTI-STAGE SUMMARIZATION
###############################################################

def multi_stage_summary(text, chunk_size=3000):
    """
    Summarize extremely long transcripts in stages.
    """

    if not text:
        return ""

    chunks = []

    for i in range(0, len(text), chunk_size):

        chunks.append(text[i:i + chunk_size])

    summaries = []

    for chunk in chunks:

        summary = summarize_text(chunk)

        summaries.append(summary)

    combined = "\n".join(summaries)

    return summarize_text(combined)
