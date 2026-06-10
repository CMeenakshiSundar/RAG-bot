from backend.llm.llm_factory import LLMFactory

from backend.services.enterprise_retrieval_service import (
    EnterpriseRetrievalService
)

from backend.utils.config import (
    APP_TITLE,
    VERSION
)

from backend.services.answer_service import (
    generate_final_answer
)

from backend.utils.logger import logger

# ==========================================================
# MAIN APPLICATION
# ==========================================================

def main():

    print("\n" + "=" * 60)
    print(f"{APP_TITLE} | v{VERSION}")
    print("=" * 60)

    logger.info(
        "Starting Enterprise RAG System..."
    )

    # ======================================================
    # LOAD LLM
    # ======================================================

    logger.info(
        "Loading LLM..."
    )

    llm = LLMFactory.get_llm()

    print("\nSystem Ready.")
    print("Type 'exit' to quit.\n")

    # ======================================================
    # INIT RETRIEVAL ENGINE
    # ======================================================

    search_engine = (
        EnterpriseRetrievalService(
            llm
        )
    )

    # ======================================================
    # CREATE CHAT SESSION
    # ======================================================
    
    session_id = (
        search_engine
        .session_manager
        .create_session()
    )
    
    # ======================================================
    # CHAT LOOP
    # ======================================================

    while True:

        question = input(
            "Ask Question:\n> "
        )

        if question.lower() == "exit":
            
            search_engine.session_manager.delete_session(
                session_id
            )
            print("\nExiting system...\n")
            break

        # ==================================================
        # RETRIEVAL
        # ==================================================

        nodes = search_engine.retrieve(
            session_id=session_id,
            question=question
        )

        # ==================================================
        # EMPTY RESULT HANDLING
        # ==================================================

        if not nodes:

            print(
                "\nNo relevant information "
                "found.\n"
            )

            continue

        # ==================================================
        # GENERATE FINAL ANSWER
        # ==================================================

        answer = generate_final_answer(
            llm,
            question,
            nodes
        )

        # ==================================================
        # STORE CLEAN MEMORY
        # ==================================================

        memory = (
            search_engine
            .session_manager
            .get_memory(session_id)
        )

        memory.add_interaction(
            question,
            answer[:500]
        )

        # ==================================================
        # DISPLAY OUTPUT
        # ==================================================

        print("\n" + "=" * 60)
        print("FINAL ANSWER")
        print("=" * 60)

        print(answer)

        print("\n" + "=" * 60)
        print("SOURCE CITATIONS")
        print("=" * 60)

        print()


# ==========================================================
# ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    main()