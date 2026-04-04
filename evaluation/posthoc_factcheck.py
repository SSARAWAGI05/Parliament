"""
Post-Hoc Fact Checker — Uniform Factual Accuracy Evaluation

Runs the same claim extraction + NLI verification pipeline on
the FINAL OUTPUT of any model architecture, regardless of whether
moderation was active during the debate.

This allows apples-to-apples factual accuracy comparison between:
    - Moderated models (which had live fact-checking)
    - Unmoderated models (which had no fact-checking)
    - Zero-shot baseline (single speech, no debate)

Reuses existing modules:
    - moderation.claim_extractor.extract_claims
    - moderation.verifier.verify_claim
    - moderation.moderator.normalize_claim, is_atomic_claim
"""

from moderation.claim_extractor import extract_claims
from moderation.verifier import verify_claim
from moderation.moderator import normalize_claim, is_atomic_claim


###############################################################
# FACT-CHECK A SINGLE OUTPUT
###############################################################

def factcheck_output(text, max_claims=10, evidence_context=None):
    """
    Run full fact-checking pipeline on a speech/output text.

    Args:
        text:       The speech or output text to fact-check
        max_claims: Maximum number of claims to verify (default 10)

    Returns:
        Dict with:
            claims_total:       Number of claims checked
            supported:          Count of SUPPORTED claims
            contradicted:       Count of CONTRADICTED claims
            mixed:              Count of MIXED claims
            unverifiable:       Count of UNVERIFIABLE claims
            hallucination_rate: contradicted / total
            factual_accuracy:   supported / (supported + contradicted)
            details:            List of per-claim results
    """

    if not text or not text.strip():
        return _empty_result()

    # Step 1: Extract claims
    print("  📝 Extracting claims...")
    raw_claims = extract_claims(text)

    if not raw_claims:
        print("  ⚠ No claims extracted.")
        return _empty_result()

    # Step 2: Filter to atomic factual claims
    filtered = [c for c in raw_claims if is_atomic_claim(c)]

    if not filtered:
        print("  ⚠ No atomic claims after filtering.")
        return _empty_result()

    # Limit claims
    filtered = filtered[:max_claims]

    print(f"  🔎 Verifying {len(filtered)} claims...")

    # Step 3: Verify each claim
    details = []
    supported = 0
    contradicted = 0
    mixed = 0
    unverifiable = 0
    overstated = 0

    for claim in filtered:

        claim = normalize_claim(claim)

        try:
            verdict, evidence, confidence, provenance = verify_claim(
                claim,
                evidence_context=evidence_context
            )
        except Exception as e:
            print(f"  ⚠ Verification error for claim: {e}")
            verdict = "UNVERIFIABLE"
            evidence = []
            confidence = 0.0
            provenance = "external"

        if verdict == "SUPPORTED":
            supported += 1
        elif verdict == "CONTRADICTED":
            contradicted += 1
        elif verdict == "OVERSTATED":
            overstated += 1
        elif verdict == "MIXED":
            mixed += 1
        else:
            unverifiable += 1

        details.append({
            "claim": claim,
            "verdict": verdict,
            "confidence": confidence,
            "provenance": provenance,
        })

    total = len(details)
    word_count = len(text.split())

    return {
        "claims_total": total,
        "supported": supported,
        "contradicted": contradicted,
        "overstated": overstated,
        "mixed": mixed,
        "unverifiable": unverifiable,
        "supported_rate": _safe_div(supported, total),
        "contradiction_rate": _safe_div(contradicted, total),
        "overstated_rate": _safe_div(overstated, total),
        "mixed_rate": _safe_div(mixed, total),
        "unverifiable_rate": _safe_div(unverifiable, total),
        "claim_density_per_100w": round(_safe_div(total, word_count) * 100, 4),
        "hallucination_rate": _safe_div(contradicted, total),
        "factual_accuracy": _safe_div(supported, supported + contradicted + overstated),
        "details": details,
    }


###############################################################
# BATCH FACT-CHECK MULTIPLE OUTPUTS
###############################################################

def factcheck_all_outputs(outputs_by_model, max_claims=10):
    """
    Fact-check final outputs from multiple models.

    Args:
        outputs_by_model: Dict {model_name: speech_text}
        max_claims:       Max claims to verify per output

    Returns:
        Dict {model_name: factcheck_result}
    """

    results = {}

    for model, text in outputs_by_model.items():

        print(f"\n🔬 Fact-checking: {model}")
        results[model] = factcheck_output(text, max_claims=max_claims)

    return results


###############################################################
# UTILITIES
###############################################################

def _safe_div(numerator, denominator):
    if denominator == 0:
        return 0.0
    return round(numerator / denominator, 4)


def _empty_result():
    return {
        "claims_total": 0,
        "supported": 0,
        "contradicted": 0,
        "overstated": 0,
        "mixed": 0,
        "unverifiable": 0,
        "supported_rate": 0.0,
        "contradiction_rate": 0.0,
        "overstated_rate": 0.0,
        "mixed_rate": 0.0,
        "unverifiable_rate": 0.0,
        "claim_density_per_100w": 0.0,
        "hallucination_rate": 0.0,
        "factual_accuracy": 0.0,
        "details": [],
    }
