import requests
import re

from config.settings import CLU_URL


###############################################################
# FACTUAL CLAIM FILTER
###############################################################

def is_factual_claim(text):

    text_l = text.lower()

    # reject rhetorical / moral / persuasion
    reject_patterns = [
        "we must",
        "i believe",
        "it is important",
        "should",
        "arguably",
        "in my opinion",
        "honourable",
        "ladies and gentlemen",
        "i urge",
        "let us",
        "it is clear that"
    ]

    if any(p in text_l for p in reject_patterns):
        return False

    # must contain factual signal
    factual_signal = (
        any(char.isdigit() for char in text)
        or any(x in text_l for x in [
            "year",
            "policy",
            "law",
            "election",
            "president",
            "minister",
            "government",
            "report",
            "data",
            "gdp",
            "budget",
            "agreement",
            "introduced",
            "passed",
            "announced",
            "launched",
            "signed"
        ])
    )

    return factual_signal


###############################################################
# CLEAN CLAIM TEXT
###############################################################

def clean_claim(line):

    # remove numbering
    line = re.sub(r"^\d+[\).\s]+", "", line)

    # remove extra whitespace
    line = re.sub(r"\s+", " ", line)

    return line.strip()


###############################################################
# MAIN EXTRACTION FUNCTION
###############################################################

def extract_claims(text):

    try:

        r = requests.post(
            CLU_URL,
            json={"text": text},
            timeout=60
        )

        r.raise_for_status()

        data = r.json()

        raw = data.get("claims", data.get("response", ""))

    except Exception as e:

        print("⚠ Claim extraction failed:", e)
        return []

    claims = []

    for line in raw.split("\n"):

        line = clean_claim(line)

        if not line:
            continue

        if len(line) < 40:
            continue

        if not is_factual_claim(line):
            continue

        claims.append(line)

    ###############################################################
    # DEDUPLICATION
    ###############################################################

    unique = []
    seen = set()

    for c in claims:
        key = c.lower()

        if key not in seen:
            unique.append(c)
            seen.add(key)

    return unique[:5]
