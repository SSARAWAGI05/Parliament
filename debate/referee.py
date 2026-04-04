"""
Referee Module
Controls debate order, fairness, and round progression.
"""

class Referee:
    """
    The Referee ensures structured debate flow.
    It controls speaking order and validates debate configuration.
    """

    def __init__(self, agents, rounds):

        if not agents:
            raise ValueError("Debate must have at least one agent.")

        if rounds <= 0:
            raise ValueError("Debate must have at least one round.")

        self.agents = agents
        self.rounds = rounds


    ###############################################################
    # GET AGENT ORDER
    ###############################################################

    def speaking_order(self):
        """
        Returns the order in which agents should speak.

        Default behavior:
        Agents speak in the order they were created.
        """

        return self.agents


    ###############################################################
    # VALIDATE AGENT BALANCE
    ###############################################################

    def validate_balance(self):
        """
        Ensures debate has equal number of agents per side.
        """

        aff = 0
        neg = 0

        for agent in self.agents:

            if agent.side == "AFFIRMATIVE":
                aff += 1

            elif agent.side == "NEGATIVE":
                neg += 1

        if aff != neg:
            raise ValueError(
                "Debate must have equal number of affirmative and negative agents."
            )


    ###############################################################
    # GET TOTAL TURNS
    ###############################################################

    def total_turns(self):
        """
        Total number of speaking turns in the debate.
        """

        return len(self.agents) * self.rounds


    ###############################################################
    # ROUND ITERATOR
    ###############################################################

    def iterate_rounds(self):
        """
        Generator that yields agents in speaking order
        across all rounds.
        """

        for r in range(self.rounds):

            for agent in self.speaking_order():

                yield r + 1, agent


    ###############################################################
    # PRINT ROUND HEADER
    ###############################################################

    def print_round_header(self, round_number):
        """
        Prints a round separator in the console.
        """

        print("\n" + "=" * 30)
        print(f" ROUND {round_number}")
        print("=" * 30 + "\n")