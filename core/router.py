"""
Debate Router

Handles round-robin routing of LLM endpoints.

Design Philosophy:
- Routing happens at DEBATE level (not inside model client)
- Each agent turn gets ONE sticky endpoint
- Retries stay on same endpoint
- Next agent → next endpoint
- Thread safe
"""

import threading
from config.settings import MODEL_URLS


class DebateRouter:

    def __init__(self):
        self.endpoints = MODEL_URLS
        self.index = 0
        self.lock = threading.Lock()

    ###############################################################
    # GET NEXT ENDPOINT (ROUND ROBIN)
    ###############################################################

    def next_endpoint(self):

        with self.lock:

            endpoint = self.endpoints[self.index]

            self.index = (self.index + 1) % len(self.endpoints)

        return endpoint


###############################################################
# GLOBAL ROUTER INSTANCE
###############################################################

router = DebateRouter()