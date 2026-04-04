"""
Hallucination Memory

Stores claims that were previously detected as incorrect.
Future agents are instructed to avoid repeating these claims.
"""

from config.settings import MAX_HALLUCINATION_MEMORY


class HallucinationMemory:
    """
    Memory store for incorrect claims detected during debate.
    """

    def __init__(self):

        self.memory = []


    ###############################################################
    # ADD INCORRECT CLAIM
    ###############################################################

    def add(self, claim):
        """
        Add a hallucinated claim to memory.
        """

        if not claim:
            return

        if claim in self.memory:
            return

        self.memory.append(claim)

        # Limit memory size
        if len(self.memory) > MAX_HALLUCINATION_MEMORY:
            self.memory.pop(0)


    ###############################################################
    # GET ALL CLAIMS
    ###############################################################

    def get_all(self):
        """
        Return all stored hallucinated claims.
        """

        return list(self.memory)


    ###############################################################
    # CHECK IF CLAIM EXISTS
    ###############################################################

    def contains(self, claim):
        """
        Check if a claim has already been marked as hallucinated.
        """

        return claim in self.memory


    ###############################################################
    # CLEAR MEMORY
    ###############################################################

    def clear(self):
        """
        Reset hallucination memory.
        """

        self.memory = []


    ###############################################################
    # MEMORY SIZE
    ###############################################################

    def size(self):
        """
        Return number of stored hallucinated claims.
        """

        return len(self.memory)


    ###############################################################
    # FORMAT MEMORY FOR PROMPTS
    ###############################################################

    def formatted(self):
        """
        Return memory formatted for agent prompts.
        """

        if not self.memory:
            return ""

        lines = ["Incorrect claims previously detected:"]

        for claim in self.memory:

            lines.append(f"- {claim}")

        return "\n".join(lines)