"""
Wikipedia Retrieval
Fetches summaries from Wikipedia for debate evidence.
"""

import wikipedia


def wiki_search(topic, sentences=6):
    """
    Retrieve a Wikipedia summary for the topic.
    """

    try:

        wikipedia.set_lang("en")

        results = wikipedia.search(topic, results=1)

        if not results:
            return None

        title = results[0]

        summary = wikipedia.summary(title, sentences=sentences)

        return {
            "title": title,
            "summary": summary,
            "url": f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"
        }

    except Exception as e:

        print("⚠ Wikipedia retrieval error:", e)

        return None


def format_wiki_result(result):
    """
    Convert Wikipedia result to evidence format.
    """

    if not result:
        return ""

    return f"[WIKI-1] {result['title']} | {result.get('url', '')} | {result['summary']}"
