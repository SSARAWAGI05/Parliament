"""
Verified Facts Memory

Stores factual claims verified by the moderator.
Future agents can use these facts to strengthen arguments.
"""

from config.settings import MAX_VERIFIED_FACTS


class VerifiedFacts:
    """
    Memory store for verified factual claims.
    """

    def __init__(self):

        self.facts = []


    ###############################################################
    # ADD VERIFIED FACT
    ###############################################################

    def add(self, claim):
        """
        Add a verified factual claim.
        """

        if not claim:
            return

        if claim in self.facts:
            return

        self.facts.append(claim)

        # Limit memory size
        if len(self.facts) > MAX_VERIFIED_FACTS:
            self.facts.pop(0)


    ###############################################################
    # GET ALL VERIFIED FACTS
    ###############################################################

    def get_all(self):
        """
        Return list of verified facts.
        """

        return list(self.facts)


    ###############################################################
    # CHECK FACT EXISTENCE
    ###############################################################

    def contains(self, claim):
        """
        Check if claim already exists in verified facts.
        """

        return claim in self.facts


    ###############################################################
    # CLEAR MEMORY
    ###############################################################

    def clear(self):
        """
        Reset verified fact memory.
        """

        self.facts = []


    ###############################################################
    # MEMORY SIZE
    ###############################################################

    def size(self):
        """
        Return number of stored verified facts.
        """

        return len(self.facts)


    ###############################################################
    # FORMAT FOR PROMPTS
    ###############################################################

    def formatted(self):
        """
        Format verified facts for inclusion in agent prompts.
        """

        if not self.facts:
            return ""

        lines = ["Verified facts from moderator:"]

        for fact in self.facts:

            lines.append(f"- {fact}")

        return "\n".join(lines)