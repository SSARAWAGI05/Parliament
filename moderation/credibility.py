"""
Source Credibility Scoring
Evaluates the reliability of a web domain used for claim verification.
"""

from urllib.parse import urlparse

from config.settings import (
    BLACKLISTED_DOMAINS,
    TRUSTED_DOMAINS
)


###############################################################
# EXTRACT DOMAIN
###############################################################

def extract_domain(url):
    """
    Extract the domain from a URL.
    """

    try:

        parsed = urlparse(url)

        return parsed.netloc.lower()

    except Exception:

        return ""


###############################################################
# DOMAIN CREDIBILITY SCORE
###############################################################

def credibility_score(url):
    """
    Assign a credibility weight to a source URL.

    Higher values indicate more reliable sources.
    """

    domain = extract_domain(url)

    if not domain:
        return 0.0


    ###########################################################
    # BLACKLISTED DOMAINS
    ###########################################################

    if any(bad in domain for bad in BLACKLISTED_DOMAINS):

        return 0.0


    ###########################################################
    # DEFAULT BASE WEIGHT
    ###########################################################

    weight = 1.0


    ###########################################################
    # GOVERNMENT SOURCES
    ###########################################################

    if ".gov" in domain:

        weight = 2.0


    ###########################################################
    # EDUCATIONAL SOURCES
    ###########################################################

    elif ".edu" in domain:

        weight = 1.8


    ###########################################################
    # TRUSTED SCIENTIFIC DOMAINS
    ###########################################################

    elif any(trusted in domain for trusted in TRUSTED_DOMAINS):

        weight = 1.7


    ###########################################################
    # NEWS / MEDIA SOURCES
    ###########################################################

    elif any(news in domain for news in [

        "bbc",
        "nytimes",
        "theguardian",
        "reuters",
        "washingtonpost"

    ]):

        weight = 1.4


    ###########################################################
    # WIKIPEDIA
    ###########################################################

    elif "wikipedia.org" in domain:

        weight = 1.3


    ###########################################################
    # BLOGS / UNKNOWN DOMAINS
    ###########################################################

    else:

        weight = 1.0


    return weight


###############################################################
# DOMAIN TYPE (OPTIONAL DEBUG)
###############################################################

def domain_type(url):
    """
    Return a human-readable label for the domain type.
    """

    domain = extract_domain(url)

    if any(b in domain for b in BLACKLISTED_DOMAINS):
        return "BLACKLISTED"

    if ".gov" in domain:
        return "GOVERNMENT"

    if ".edu" in domain:
        return "EDUCATIONAL"

    if any(t in domain for t in TRUSTED_DOMAINS):
        return "SCIENTIFIC"

    if "wikipedia.org" in domain:
        return "REFERENCE"

    return "GENERAL"