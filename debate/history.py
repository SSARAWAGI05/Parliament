"""
Debate History Management
Handles transcript storage, summarization, and context compression
"""

from config.settings import (
    TRANSCRIPT_SUMMARY_TRIGGER,
    SUMMARY_MAX_WORDS,
    SUMMARY_TEMPERATURE
)

from llm.model_client import safe_generate


class DebateHistory:
    """
    Stores and manages the debate transcript.
    Handles summarization to avoid context overflow.
    """

    def __init__(self):

        self.transcript = ""
        self.turn_counter = 1
        self.turns = []
        self._summary_cache = ""
        self._summary_cache_key = None


    ###############################################################
    # ADD TURN
    ###############################################################

    def add_turn(self, agent_name, side, speech):
        """
        Add a new speech turn to the transcript.
        """

        entry = f"\nTurn {self.turn_counter} — {agent_name} ({side})\n{speech}\n"

        self.transcript += entry
        self.turns.append(entry.strip())

        self.turn_counter += 1


    ###############################################################
    # GET FULL TRANSCRIPT
    ###############################################################

    def get_full_transcript(self):
        """
        Return the full transcript.
        """

        return self.transcript


    ###############################################################
    # GET CONTEXT FOR AGENTS
    ###############################################################

    def get_context(self, verified_facts=None):
        """
        Return either full transcript or summarized history
        depending on transcript length.
        """

        if not self._should_summarize():
            return self.transcript

        recent_limit = 2
        recent = self.get_recent_turns(limit=recent_limit)
        summary = self.summarize_history(
            verified_facts=verified_facts,
            recent_limit=recent_limit
        )

        return f"""{summary}

=== MOST RECENT TURNS (KEEP THESE EXACT) ===
{recent}"""


    ###############################################################
    # SUMMARIZE HISTORY
    ###############################################################

    def summarize_history(self, verified_facts=None, recent_limit=2):
        """
        Compress debate history to avoid context overflow.
        """

        older_turns = self.turns[:-recent_limit] if len(self.turns) > recent_limit else self.turns
        transcript_for_summary = "\n\n".join(older_turns).strip() or self.transcript
        verified_block = "\n".join(
            f"- {fact}" for fact in (verified_facts or []) if fact.strip()
        ) or "None"
        cache_key = (transcript_for_summary, verified_block)

        if self._summary_cache_key == cache_key and self._summary_cache:
            return self._summary_cache

        prompt = f"""
Summarize the following prior debate context for a FUTURE DEBATER.

Rules:
- Keep the strongest arguments from both sides
- Keep the strongest rebuttals from both sides
- Keep moderator-approved verified facts that later speakers should preserve
- Keep unresolved arguments that still need answering
- Remove repetition
- Preserve factual claims and numbers exactly
- Do NOT introduce new claims
- Do NOT distort evidence
- Prefer crisp bullet-like prose over long paragraphs
- Limit to {SUMMARY_MAX_WORDS} words

Format:
=== AFFIRMATIVE CORE ===
- 3-5 strongest affirmative arguments still worth using

=== NEGATIVE CORE ===
- 3-5 strongest negative arguments still worth using

=== KEY REBUTTALS TO PRESERVE ===
- strongest rebuttals that changed the state of the debate

=== VERIFIED FACTS TO PRESERVE ===
- only moderator-approved facts that are safe to reuse

=== UNRESOLVED DISPUTES / OPEN TARGETS ===
- key disputes, weaknesses, or unanswered attacks the next speaker should address

Verified facts:
{verified_block}

Earlier transcript to compress:
{transcript_for_summary}
"""

        summary = safe_generate(
            prompt,
            temperature=SUMMARY_TEMPERATURE,
            min_words=120,
            min_sentences=2
        )

        summary = summary.strip()
        self._summary_cache = summary
        self._summary_cache_key = cache_key
        return summary


    def get_recent_turns(self, limit=2):
        if not self.turns:
            return "None"
        return "\n\n".join(self.turns[-limit:])

    def _should_summarize(self):
        """
        Start summarizing earlier than the hard overflow point so prompts stay stable.
        """

        early_trigger = max(2200, int(TRANSCRIPT_SUMMARY_TRIGGER * 0.55))
        return len(self.transcript) >= early_trigger or len(self.turns) >= 4


    ###############################################################
    # CLEAR HISTORY
    ###############################################################

    def reset(self):
        """
        Reset debate history for a new debate.
        """

        self.transcript = ""
        self.turn_counter = 1
        self.turns = []
        self._summary_cache = ""
        self._summary_cache_key = None
