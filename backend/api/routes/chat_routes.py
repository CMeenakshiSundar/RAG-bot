from fastapi import APIRouter

import time

from pydantic import BaseModel

from fastapi.responses import (
    StreamingResponse
)

from backend.services.answer_service import (
    generate_final_answer
)

from backend.api.dependencies import (
    search_engine,
    llm
)

router = APIRouter()

# ==========================================================
# REQUEST MODEL
# ==========================================================

class ChatRequest(BaseModel):

    session_id: str

    message: str

    chat_history: list = []

# ==========================================================
# STREAM RESPONSE GENERATOR
# ==========================================================

async def stream_generator(

    answer
):
    yield f"data: {answer} \n\n"

# ==========================================================
# CHAT ENDPOINT
# ==========================================================

@router.post("/chat")

def chat(request: ChatRequest):
    
    start_time = time.time()

    # ======================================================
    # VALIDATE SESSION
    # ======================================================

    memory = (

        search_engine
        .session_manager
        .get_memory(
            request.session_id
        )
    )

    if not memory:

        return {

            "answer":
            "Invalid session.",

            "citations":
            []
        }

    # ======================================================
    # RETRIEVAL
    # ======================================================

    nodes = search_engine.retrieve(

        session_id=request.session_id,

        question=request.message
    )

    if not nodes:

        async def no_result():
            yield (
                "data: No relevant "
                "information found.\n\n"
            )
            
        return StreamingResponse(
            no_result(),
            media_type=
            "text/event-stream"
        )

    # ======================================================
    # GENERATE FINAL ANSWER
    # ======================================================

    try:
        answer = generate_final_answer(
            llm,
            request.message,
            nodes
        )

    except Exception as e:
        print("\n===== ANSWER ERROR =====")

        print(type(e).__name__)

        print(str(e))

        print("========================\n")

        raise

    # ======================================================
    # STORE MEMORY
    # ======================================================

    memory.add_interaction(

        request.message,

        answer[:500]
    )

    # ======================================================
    # BUILD CITATIONS
    # ======================================================
    
    end_time = time.time()
    
    print(
        f"\n[INFO] Response Time: "
        f"{end_time - start_time:.2f}s\n"
    )

    return {

        "answer":
        answer,

    }

# ==========================================================
# STREAM CHAT ENDPOINT
# ==========================================================

@router.post("/chat/stream")

async def stream_chat(
    request: ChatRequest,
):
    start_time = time.time()


    # ======================================================
    # VALIDATE SESSION
    # ======================================================

    memory = (

        search_engine
        .session_manager
        .get_memory(
            request.session_id
        )
    )

    if not memory:

        return {

            "answer":
            "Invalid session."
        }
    
    # ======================================================
    # RETRIEVAL
    # ======================================================

    nodes = search_engine.retrieve(

        session_id=request.session_id,

        question=request.message
    )

    if not nodes:

        async def no_result():
            yield (
                "data: No relevant information found.\n\n"
                )
        return StreamingResponse(
            no_result(),
            media_type="text/event-stream"
        )

    # ======================================================
    # GENERATE ANSWER
    # ======================================================

    try:
        answer = generate_final_answer(
            llm,
            request.message,
            nodes
        )

    except Exception as e:
        print("\n===== ANSWER ERROR =====")

        print(type(e).__name__)

        print(str(e))

        print("========================\n")

        raise

    # ======================================================
    # STORE MEMORY
    # ======================================================

    memory.add_interaction(

        request.message,

        answer[:500]
    )

    # ======================================================
    # STREAM RESPONSE
    # ======================================================
    
    end_time = time.time()
    print(
        f"\n[INFO] Stream Response Time: "
        f"{end_time - start_time:.2f}s\n"
    )

    return StreamingResponse(

        stream_generator(
            answer
        ),

        media_type="text/event-stream"
    )