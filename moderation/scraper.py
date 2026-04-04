"""
Web Scraper Module
Fetches and extracts readable text from webpages for claim verification.
"""

import requests
from bs4 import BeautifulSoup

from config.settings import (
    SCRAPER_USER_AGENT,
    MIN_SCRAPED_TEXT_LENGTH
)

###############################################################
# OPTIONAL: TRAFILATURA (BETTER EXTRACTION)
###############################################################

try:

    import trafilatura

    TRAFILATURA_AVAILABLE = True

except Exception:

    TRAFILATURA_AVAILABLE = False


###############################################################
# CLEAN TEXT
###############################################################

def clean_text(text):
    """
    Basic text cleaning and whitespace normalization.
    """

    if not text:
        return ""

    cleaned = " ".join(text.split())

    return cleaned


###############################################################
# TRAFILATURA EXTRACTION
###############################################################

def extract_with_trafilatura(url):
    """
    Extract main article content using Trafilatura.
    """

    try:

        downloaded = trafilatura.fetch_url(url)

        if not downloaded:
            return ""

        text = trafilatura.extract(downloaded)

        if not text:
            return ""

        return clean_text(text)

    except Exception:

        return ""


###############################################################
# BEAUTIFULSOUP FALLBACK SCRAPER
###############################################################

def extract_with_bs4(url):
    """
    Fallback HTML scraping using BeautifulSoup.
    """

    try:

        response = requests.get(

            url,

            headers={"User-Agent": SCRAPER_USER_AGENT},

            timeout=10

        )

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        ########################################################
        # REMOVE NOISE ELEMENTS
        ########################################################

        for tag in soup(["script", "style", "nav", "footer", "aside"]):
            tag.extract()

        text = soup.get_text(separator=" ")

        text = clean_text(text)

        return text

    except Exception:

        return ""


###############################################################
# BLOCKED PAGE DETECTION
###############################################################

def is_blocked_page(text):
    """
    Detect pages blocked by captchas or bot protection.
    """

    if not text:
        return True

    blocked_markers = [

        "captcha",
        "access denied",
        "enable javascript",
        "verify you are human"

    ]

    sample = text[:500].lower()

    return any(marker in sample for marker in blocked_markers)


###############################################################
# MAIN SCRAPER FUNCTION
###############################################################

def scrape(url):
    """
    Extract readable text from a webpage.

    Pipeline:
    1. Try Trafilatura (best extraction)
    2. Fallback to BeautifulSoup scraping
    3. Validate result
    """

    text = ""

    ###########################################################
    # ATTEMPT TRAFILATURA EXTRACTION
    ###########################################################

    if TRAFILATURA_AVAILABLE:

        text = extract_with_trafilatura(url)

    ###########################################################
    # FALLBACK TO BEAUTIFULSOUP
    ###########################################################

    if not text:

        text = extract_with_bs4(url)

    ###########################################################
    # VALIDATION
    ###########################################################

    if not text:

        return ""

    if is_blocked_page(text):

        return ""

    if len(text) < MIN_SCRAPED_TEXT_LENGTH:

        return ""

    ###########################################################
    # LIMIT TEXT SIZE
    ###########################################################

    return text[:7000]