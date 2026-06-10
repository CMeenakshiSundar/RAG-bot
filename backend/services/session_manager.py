import uuid

from backend.services.conversation_memory import (
    ConversationMemory
)

from backend.utils.logger import logger


# ==========================================================
# SESSION MANAGER
# ==========================================================

class SessionManager:

    """
    Handles:
    - chat sessions
    - session memory isolation
    - temporary conversation storage
    """

    def __init__(self):

        self.sessions = {}

    # ======================================================
    # CREATE SESSION
    # ======================================================

    def create_session(self):

        session_id = str(
            uuid.uuid4()
        )

        self.sessions[session_id] = (
            ConversationMemory()
        )

        logger.info(
            f"Session created: "
            f"{session_id}"
        )

        return session_id

    # ======================================================
    # GET SESSION MEMORY
    # ======================================================

    def get_memory(self,session_id):
        if session_id not in self.sessions:
            self.sessions[session_id] = (
                ConversationMemory()
            )

        return self.sessions[session_id]

    # ======================================================
    # DELETE SESSION
    # ======================================================

    def delete_session(
        self,
        session_id
    ):

        if session_id in self.sessions:

            del self.sessions[
                session_id
            ]

            logger.info(
                f"Session deleted: "
                f"{session_id}"
            )