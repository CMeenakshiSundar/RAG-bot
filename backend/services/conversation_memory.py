from collections import deque

from backend.utils.logger import logger


# ==========================================================
# CONVERSATION MEMORY
# ==========================================================

class ConversationMemory:

    """
    Stores short-term
    conversation history.
    """

    def __init__(
        self,
        max_history=5
    ):

        self.history = deque(
            maxlen=max_history
        )

        logger.info(
            "Conversation memory initialized"
        )

    # ======================================================
    # ADD MESSAGE
    # ======================================================

    def add_interaction(
        self,
        user_enhanced_query,
        assistant_response
    ):

        self.history.append({

            "enhanced_query":
            user_enhanced_query,

            "response":
            assistant_response
        })

    # ======================================================
    # GET HISTORY
    # ======================================================

    def get_history(self):

        return list(self.history)

    # ======================================================
    # BUILD CONTEXT
    # ======================================================

    def build_context(self):

        if not self.history:

            return ""

        context_parts = []

        for interaction in self.history:

            block = f"""

User:
{interaction['enhanced_query']}

Assistant:
{interaction['response']}

"""

            context_parts.append(block)

        return "\n".join(
            context_parts
        )

    # ======================================================
    # CLEAR MEMORY
    # ======================================================

    def clear(self):

        self.history.clear()

        logger.info(
            "Conversation memory cleared"
        )