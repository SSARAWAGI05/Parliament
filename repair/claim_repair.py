"""
Claim Repair Module

Repairs incorrect factual claims detected by the moderator
without regenerating the entire speech.
"""

from llm.model_client import safe_generate
from config.settings import MAX_REPAIR_ATTEMPTS


###############################################################
# FORMAT MODERATION EVIDENCE
###############################################################

def format_moderation_results(results):
    """
    Convert moderation results into readable text
    that the repair model can use.
    """

    lines = []

    for r in results:

        claim = r["claim"]
        verdict = r["verdict"]
        confidence = r["confidence"]

        lines.append(
            f"Claim: {claim}\nVerdict: {verdict}\nConfidence: {confidence}\n"
        )

        evidence_list = r.get("evidence", [])

        for ev in evidence_list:

            src = ev.get("source", "")
            quote = ev.get("quote", "")

            lines.append(f"Evidence Source: {src}")
            lines.append(f"Evidence Quote: {quote}\n")

    return "\n".join(lines)


###############################################################
# REPAIR PROMPT
###############################################################

def build_repair_prompt(original_speech, incorrect_claims, moderation_results):
    """
    Build the repair prompt given incorrect claims.
    """

    claim_list = "\n".join(f"- {c}" for c in incorrect_claims)

    evidence_text = format_moderation_results(moderation_results)

    prompt = f"""
You are a fact-checking editor.

The following debate speech contains incorrect factual claims.

Incorrect Claims:
{claim_list}

Moderator Evidence:
{evidence_text}

Your task:

1. Rewrite ONLY the parts of the speech containing incorrect claims.
2. Remove or correct false statements.
3. Replace incorrect claims with evidence-supported statements if possible.
4. Do NOT invent statistics or studies.
5. Preserve the original structure and rhetorical flow.
6. Keep the speech persuasive and coherent.

Original Speech:
{original_speech}

Return the corrected speech only.
"""

    return prompt


###############################################################
# CLAIM REPAIR FUNCTION
###############################################################

def repair_speech(speech, incorrect_claims, moderation_results):
    """
    Attempt to repair a speech containing incorrect claims.
    """

    repaired = speech

    for attempt in range(2):

        if not incorrect_claims:
            return repaired

        print(f"🔧 Repair attempt {attempt+1}")

        prompt = build_repair_prompt(
            repaired,
            incorrect_claims,
            moderation_results
        )

        try:

            repaired = safe_generate(
                prompt,
                temperature=0.3,
                min_words=160,
                min_sentences=5
            )

        except Exception as e:

            print("Repair model error:", e)
            return speech

    return repaired.strip()
