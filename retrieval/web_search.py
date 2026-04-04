"""
Web Search Retrieval
Fetches web search snippets using DuckDuckGo.
"""

from ddgs import DDGS
import re

from moderation.scraper import scrape

try:
    import nltk
    from nltk.tokenize import sent_tokenize
except Exception:
    sent_tokenize = None


def web_search(query, max_results=5):
    """
    Perform a DuckDuckGo search and return structured results.
    """

    results_list = []

    try:

        with DDGS() as ddgs:

            results = ddgs.text(query, max_results=max_results)

            for r in results:

                results_list.append({

                    "title": r.get("title", ""),
                    "snippet": r.get("body", ""),
                    "url": r.get("href", "")

                })

    except Exception as e:

        print("⚠ Web search error:", e)

    return results_list


def _best_factual_sentences(text, limit=2):
    if not text:
        return []

    if sent_tokenize:
        sentences = sent_tokenize(text)
    else:
        sentences = re.split(r"(?<=[.!?])\s+", text)

    scored = []
    for sentence in sentences:
        sentence = " ".join(sentence.split()).strip()
        if len(sentence) < 60 or len(sentence) > 320:
            continue
        score = 0
        if any(ch.isdigit() for ch in sentence):
            score += 1
        if any(word in sentence.lower() for word in [
            "study", "report", "data", "research", "survey",
            "policy", "government", "analysis", "found", "according"
        ]):
            score += 1
        scored.append((score, sentence))

    scored.sort(key=lambda item: (-item[0], -len(item[1])))
    return [sentence for _, sentence in scored[:limit]]


def enrich_web_results(results, scrape_top_k=3, evidence_sentences=2):
    """
    Add scraped factual sentences to the raw search results.
    """

    enriched = []

    for index, result in enumerate(results):
        entry = dict(result)
        if index < scrape_top_k:
            text = scrape(result.get("url", ""))
            entry["extracted_sentences"] = _best_factual_sentences(text, limit=evidence_sentences)
        else:
            entry["extracted_sentences"] = []
        enriched.append(entry)

    return enriched


def format_web_results(results):
    """
    Convert web search results into text evidence format.
    """

    formatted = []

    for i, r in enumerate(results, start=1):
        parts = [f"[WEB-{i}] {r.get('title', '').strip()}"]
        if r.get("url"):
            parts.append(r["url"])
        if r.get("snippet"):
            parts.append(r["snippet"].strip())
        for sentence in r.get("extracted_sentences", []):
            parts.append(sentence.strip())
        formatted.append(" | ".join([p for p in parts if p]))

    return "\n".join(formatted)
