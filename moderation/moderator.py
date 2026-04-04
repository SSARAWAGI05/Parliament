"""
Epistemic Moderator Module
Performs structured claim extraction, normalization,
verification and epistemic scoring.
"""

from moderation.claim_extractor import extract_claims
from moderation.verifier import verify_claim


###############################################################
# CLAIM FILTER
###############################################################

def is_atomic_claim(claim):
    """
    Filter out rhetorical / vague / meta statements.
    """

    if len(claim) < 25:
        return False

    blacklist = [
        "i believe",
        "we must",
        "it is important",
        "this debate",
        "honourable",
        "ladies and gentlemen",
        "in conclusion",
        "it is clear",
        "should be",
        "ought to"
    ]

    lower = claim.lower()

    for b in blacklist:
        if b in lower:
            return False

    return True


###############################################################
# CLAIM NORMALIZATION
###############################################################

def normalize_claim(claim):
    """
    Normalize claim for verification stability.
    """

    claim = claim.strip()
    claim = claim.replace("  ", " ")
    claim = claim.replace("’", "'")
    claim = claim.replace("–", "-")

    return claim


###############################################################
# FORMAT EVIDENCE
###############################################################

def format_evidence(evidence):

    formatted = []

    for item in evidence:
        provenance = "external"
        if isinstance(item, dict):
            url = item.get("source", "")
            quote = item.get("quote", "")
            entailment = item.get("entailment_score", 0)
            contradiction = item.get("contradiction_score", 0)
            provenance = item.get("provenance", "external")
        else:
            if len(item) == 5:
                url, quote, entailment, contradiction, provenance = item
            else:
                url, quote, entailment, contradiction = item

        formatted.append({
            "source": url,
            "quote": quote,
            "entailment_score": round(entailment, 3),
            "contradiction_score": round(contradiction, 3),
            "provenance": provenance,
        })

    return formatted


###############################################################
# VERIFY CLAIMS (EPISTEMIC VERSION)
###############################################################

def verify_claims(claims, evidence_context=None):

    results = []

    for claim in claims:

        claim = normalize_claim(claim)

        print(f"\n🔎 Verifying claim: {claim}")

        verdict, evidence, confidence, provenance = verify_claim(
            claim,
            evidence_context=evidence_context
        )

        #######################################################
        # EPISTEMIC CONFIDENCE SHAPING
        #######################################################

        if verdict == "SUPPORTED":
            epistemic_score = confidence

        elif verdict == "CONTRADICTED":
            epistemic_score = -confidence

        elif verdict == "OVERSTATED":
            epistemic_score = -confidence * 0.4

        elif verdict == "MIXED":
            epistemic_score = confidence * 0.2

        else:
            epistemic_score = 0

        results.append({

            "claim": claim,
            "verdict": verdict,
            "confidence": confidence,
            "epistemic_score": epistemic_score,
            "evidence": format_evidence(evidence),
            "provenance": provenance,

        })

    return results


###############################################################
# MAIN MODERATOR FUNCTION
###############################################################

def moderate(answer, evidence_context=None):

    ###########################################################
    # EXTRACT
    ###########################################################

    raw_claims = extract_claims(answer)

    if not raw_claims:

        print("⚠ No verifiable claims detected.")
        return []

    ###########################################################
    # FILTER
    ###########################################################

    filtered = [c for c in raw_claims if is_atomic_claim(c)]

    if not filtered:

        print("⚠ No atomic claims after filtering.")
        return []

    ###########################################################
    # VERIFY
    ###########################################################

    results = verify_claims(filtered, evidence_context=evidence_context)

    ###########################################################
    # SUMMARY
    ###########################################################

    supported = 0
    contradicted = 0
    mixed = 0
    unverifiable = 0
    overstated = 0

    for r in results:

        verdict = r["verdict"]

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

    print("\nModerator Summary:")
    print("SUPPORTED:", supported)
    print("CONTRADICTED:", contradicted)
    print("OVERSTATED:", overstated)
    print("MIXED:", mixed)
    print("UNVERIFIABLE:", unverifiable)

    return results
