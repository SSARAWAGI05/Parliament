"""
ArXiv Retrieval
Fetches research paper summaries from ArXiv.
"""

import arxiv


def arxiv_search(query, max_results=1):
    """
    Retrieve research papers from ArXiv.
    """

    papers = []

    try:

        client = arxiv.Client()

        search = arxiv.Search(

            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.Relevance

        )

        for r in client.results(search):

            papers.append({

                "title": r.title,
                "summary": r.summary[:600],
                "url": r.entry_id

            })

    except Exception as e:

        print("⚠ ArXiv retrieval error:", e)

    return papers


def format_arxiv_results(results):
    """
    Convert ArXiv papers into evidence format.
    """

    formatted = []

    for i, r in enumerate(results, start=1):

        formatted.append(
            f"[PAPER-{i}] {r['title']} | {r['url']} | {r['summary']}"
        )

    return "\n".join(formatted)
