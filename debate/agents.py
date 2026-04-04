"""
Debate Agents
Handles agent personas, evidence retrieval, planning and speech generation.
"""

from config.settings import MIN_SPEECH_WORDS
from llm.model_client import safe_generate

from retrieval.web_search import web_search, enrich_web_results, format_web_results
from retrieval.wiki_search import wiki_search, format_wiki_result
from retrieval.arxiv_search import arxiv_search, format_arxiv_results


AFFIRMATIVE_PERSONAS = [
    "Evidence-led policy advocate who builds the strongest case from verified empirical support",
    "Strategic rebuttal specialist who dismantles the opposition and converts debate pressure into a clean affirmative case",
    "Synthesis-focused closer who turns scattered arguments into a unified, persuasive final position"
]


NEGATIVE_PERSONAS = [
    "Evidence-led policy skeptic who stress-tests weak assumptions and implementation risks",
    "Strategic rebuttal specialist who exposes overclaiming and forces the affirmative to defend its weakest links",
    "Synthesis-focused closer who turns the opposition's weak points into a coherent negative case"
]


class DebateAgent:

    def __init__(self, agent_id, side, persona):
        self.id = agent_id
        self.side = side
        self.persona = persona
        self.current_endpoint = None
        self.name = f"{side[:3]}-{agent_id}"

    def gather_evidence(self, topic):
        queries = self._build_queries(topic)

        web = ""
        wiki = ""
        papers = ""

        try:
            combined = []
            seen_urls = set()
            for query in queries:
                for result in web_search(query, max_results=4):
                    url = result.get("url", "")
                    if url and url not in seen_urls:
                        combined.append(result)
                        seen_urls.add(url)
                    if len(combined) >= 6:
                        break
                if len(combined) >= 6:
                    break

            web_results = enrich_web_results(combined, scrape_top_k=4, evidence_sentences=2)
            web = format_web_results(web_results) if web_results else ""
        except Exception:
            web = ""

        try:
            wiki_result = wiki_search(topic)
            wiki = format_wiki_result(wiki_result) if wiki_result else ""
        except Exception:
            wiki = ""

        try:
            papers_raw = arxiv_search(queries[0], max_results=3)
            papers = format_arxiv_results(papers_raw) if papers_raw else ""
        except Exception:
            papers = ""

        evidence_sections = [x for x in [web, wiki, papers] if x]
        raw_evidence = "\n".join(evidence_sections)

        if not raw_evidence.strip():
            return "No external evidence retrieved."

        return raw_evidence[:12000]

    def plan(self, topic, history, evidence, verified_facts=None, endpoint=None, repair_brief=None):
        verified_section = "\n".join(verified_facts) if verified_facts else "None"
        repair_section = self._format_repair_brief(repair_brief)

        prompt = f"""
PRIVATE STRATEGY MODE.

You are preparing debate strategy notes.

Persona:
{self.persona}

Debate Position:
{self.side}

Topic:
{topic}

Debate So Far:
{history}

Evidence:
{evidence}

Verified Facts Safe To Reuse:
{verified_section}

Repair Brief:
{repair_section}

Output structured reasoning plan with these headings only:
1. role objective for this turn
2. strongest usable factual anchors
3. best rebuttal target from the opposition
4. evidence ids to cite for each anchor
5. cautious reasoning when evidence is weak
6. strongest closing move

Rules:
- Every factual idea must map to a citation id from the evidence block.
- If evidence is ambiguous or absent, explicitly mark the point as LOGIC-ONLY.
- Never reuse contradicted claims from the repair brief or hallucination memory.
- If a claim is marked REMOVE, do not restate it.
- If a claim is marked HEDGE, rewrite it as cautious reasoning, not fact.
- If a claim is marked REPLACE_WITH_VERIFIED, substitute only from verified facts.
- Prefer 2-4 high-confidence anchors over many weak claims.
- Do NOT write full sentences or speeches.
"""

        return safe_generate(
            prompt,
            endpoint=endpoint,
            temperature=0.35,
            min_words=60,
            min_sentences=1
        )

    def speak(
        self,
        topic,
        history,
        evidence,
        plan,
        hallucination_memory=None,
        verified_facts=None,
        last_speaker=None,
        endpoint=None,
        repair_brief=None
    ):

        avoid_section = "\n".join(hallucination_memory) if hallucination_memory else "None"
        verified_section = "\n".join(verified_facts) if verified_facts else "None"
        repair_section = self._format_repair_brief(repair_brief)
        side_instructions = self._side_specific_instructions()

        prompt = f"""
You are {self.name}, a professional Oxford Union debater.

Persona:
{self.persona}

Debate Side:
{self.side}

Side Mission:
{side_instructions}

Role Focus:
{self._role_specific_instructions()}

DEBATE CONTEXT

Topic:
{topic}

Previous speaker:
{last_speaker if last_speaker else "None (you are the first speaker)"}

Debate history:
{history}

AVAILABLE MATERIAL

Evidence facts:
{evidence}

Strategy notes:
{plan}

Verified facts safe to reuse:
{verified_section}

Incorrect claims to avoid:
{avoid_section}

Repair brief:
{repair_section}

CRITICAL RULES

1. Use the evidence block as the only factual source of truth.
2. Every factual claim must map to a specific evidence identifier already present in the evidence block.
3. Never cite an identifier unless you explain the supported claim in the same sentence.
4. If no evidence identifier supports a sentence, the sentence must be reasoning rather than fact.
5. If evidence is weak or ambiguous, use cautious language and logical reasoning instead of concrete factual assertions.
6. Never reuse contradicted claims listed in incorrect claims to avoid or in the repair brief.
7. Claims marked REMOVE in the repair brief must disappear completely.
8. Claims marked HEDGE may only reappear as cautious reasoning, not as asserted facts.
9. Claims marked REPLACE_WITH_VERIFIED may only be replaced using the verified facts section.
10. Do not fabricate statistics, studies, journals, quotes, URLs, or citation identifiers.
11. Do not cite sources not present in the evidence block.
12. Do not use outside knowledge, training knowledge, or assumptions.
13. If a previous speaker exists, directly rebut at least one of their claims. If no previous speaker exists, do not perform rebuttal.
14. Prefer fewer stronger claims to many weaker claims.
15. Aim for 2-4 evidence-backed anchors total, then use reasoning and rebuttal around them.
16. If you are unsure about a factual claim, soften it instead of asserting it.

VALID EVIDENCE IDENTIFIER FORMATS

[WEB-1]
[WEB-2]
[WIKI-1]
[PAPER-1]

SPEECH STRUCTURE

1. Opening statement aligned with your side.
2. Rebuttal of the previous speaker when applicable.
3. Evidence-backed reasoning with explicit evidence ids.
4. Additional arguments or counterarguments.
5. Strong persuasive conclusion.

OUTPUT FORMAT

Output only the speech text.
No headings.
No bullet points.
No markdown.
No planning notes.

SPEECH LENGTH

The speech must contain at least {MIN_SPEECH_WORDS} words.

Begin the speech immediately.
"""

        speech = safe_generate(
            prompt,
            endpoint=endpoint,
            temperature=0.15,
            min_words=max(180, MIN_SPEECH_WORDS - 40),
            min_sentences=6
        )
        return speech.strip()

    def _side_specific_instructions(self):
        if self.side == "AFFIRMATIVE":
            return (
                "You must defend the topic statement, rebut the negative side, "
                "and never concede the proposition."
            )

        return (
            "You must oppose the topic statement, challenge the affirmative side, "
            "and never reinforce the proposition."
        )

    def _build_queries(self, topic):
        neutral = f"{topic} evidence data research analysis"
        if self.side == "AFFIRMATIVE":
            side_query = f"{topic} benefits support outcomes evidence"
        else:
            side_query = f"{topic} risks criticism limitations counterarguments evidence"
        role_query = f"{topic} {self.persona} empirical evidence"
        return [neutral, side_query, role_query]

    def _role_specific_instructions(self):
        if self.id == 1:
            return (
                "You are the evidence lead. Establish the clearest thesis, anchor it in the most reliable facts, "
                "and rebut the strongest immediate opposing point."
            )
        if self.id == 2:
            return (
                "You are the rebuttal and synthesis lead. Prioritize the opponent's weakest supported point, "
                "expose overclaiming, and leave the side with a sharper overall narrative than before."
            )
        return (
            "You are a specialist extender. Add one distinct high-value angle that has not already been developed, "
            "and tighten the side's overall coherence."
        )

    def _format_repair_brief(self, repair_brief):
        if not repair_brief:
            return "No repair brief. Write the best evidence-grounded speech from scratch."

        contradicted = "\n".join(
            f"- REMOVE: {item['claim']}" for item in repair_brief.get("contradicted", [])
        ) or "None"
        hedge = "\n".join(
            f"- HEDGE: {item['claim']}" for item in repair_brief.get("mixed_or_unverifiable", [])
        ) or "None"
        replace = "\n".join(
            f"- REPLACE_WITH_VERIFIED: {item}" for item in repair_brief.get("verified_facts", [])
        ) or "None"

        return f"""
Claims you must remove:
{contradicted}

Claims you may only hedge:
{hedge}

Verified facts safe to reuse:
{replace}
""".strip()
