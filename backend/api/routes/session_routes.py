from fastapi import APIRouter

from backend.services.enterprise_retrieval_service import (
    EnterpriseRetrievalService
)

router = APIRouter()

from backend.api.dependencies import (
    search_engine
)

# ==========================================================
# CREATE SESSION
# ==========================================================

@router.post("/session/create")

def create_session():

    session_id = (

        search_engine
        .session_manager
        .create_session()
    )

    return {

        "session_id":
        session_id
    }


# ==========================================================
# DELETE SESSION
# ==========================================================

@router.delete(
    "/session/{session_id}"
)

def delete_session(
    session_id: str
):

    (
        search_engine
        .session_manager
        .delete_session(session_id)
    )

    return {

        "message":
        "Session deleted"
    }