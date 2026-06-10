from backend.routing.query_router import QueryRouter
from backend.retrieval.cross_encoder_reranker import CrossEncoderReranker
from backend.embeddings.embedding_model import EmbeddingModel
from backend.retrieval.bm25_retriever import BM25Retriever
from backend.retrieval.metadata_ranker import MetadataRanker
from backend.retrieval.hybrid_fusion import HybridFusion
from backend.embeddings.faiss_index import FAISSIndex
from backend.database.document_repository import DocumentRepository
from backend.services.session_manager import SessionManager
from backend.utils.logger import logger

# ==========================================================
# ENTERPRISE RETRIEVAL SERVICE
# ==========================================================

class EnterpriseRetrievalService:
    """
    Handles:
    - semantic routing
    - semantic retrieval
    - hybrid retrieval
    - conversational retrieval
    """

    def __init__(self, llm):
        self.llm = llm
        self.embedding_model = EmbeddingModel()
        self.repository = DocumentRepository()
        self.router = QueryRouter()

        # ==================================================
        # LOAD ALL CHUNKS
        # ==================================================
        all_chunks = self.repository.get_all_chunks()
        subject_chunks = {}

        for chunk in all_chunks:
            subject = chunk.get("department")

            if subject not in subject_chunks:
                subject_chunks[subject] = []

            subject_chunks[subject].append(chunk)

        # ==================================================
        # REGISTER SUBJECTS
        # ==================================================
        self.router.register_subjects(subject_chunks)
        self.reranker = CrossEncoderReranker()
        self.session_manager = SessionManager()
        self.bm25 = BM25Retriever()

    # ======================================================
    # LOAD GLOBAL FAISS INDEX
    # ======================================================
    def load_department_index(self, department_name):
        faiss_db = FAISSIndex()
        faiss_db.load("generated_index/faiss")
        return faiss_db

    # ======================================================
    # RETRIEVE
    # ======================================================
    def retrieve(self, session_id, question, top_k=5):
        # ==================================================
        # STEP 1: MEMORY
        # ==================================================
        memory = self.session_manager.get_memory(session_id)
        conversation_context = memory.build_context()
        
        # ==============================================
        # FOLLOW-UP CONTEXT ENRICHMENT
        # ==============================================

        followup_words = [
            "it",
            "its",
            "they",
            "them",
            "that",
            "those"
        ]

        question_lower = (
            question.lower()
        )

        is_followup = any(
            word in question_lower
            for word in followup_words
        )

        if (
            is_followup
            and conversation_context.strip()
        ):
            history = memory.get_history()
            previous_user_question = ""

            for interaction in reversed(history):
                content = (
                    interaction["enhanced_query"]
                    .strip()
                )

                if (
                    content.lower()
                    != question.lower()
                ):
                        
                    previous_user_question = (
                        content
                    )

                    print()

                    break
                   
            retrieval_query = f"""
            
            Topic:
            {previous_user_question}

            Focus:
            {question}
            """
        else:
            retrieval_query = question

        print(
            "\n===== RETRIEVAL QUERY ====="
        )

        print(
            retrieval_query
        )

        print(
            "===========================\n"
        )

        # ==================================================
        # STEP 3: SEMANTIC ROUTING
        # ==================================================
        department = self.router.route(retrieval_query)

        if not department:
            logger.warning("No subject identified")
            return []

        # ==================================================
        # STEP 4: LOAD FAISS
        # ==================================================
        faiss_db = self.load_department_index(department)

        # ==================================================
        # STEP 5: SEMANTIC SEARCH
        # ==================================================
        all_semantic_results = []

        query_embedding = self.embedding_model.encode(retrieval_query)
        all_semantic_results = faiss_db.search(
            query_embedding,
               top_k=15
        )

        # ==================================================
        # FILTER BY SUBJECT
        # ==================================================
        all_semantic_results = [
            result
            for result in all_semantic_results
            if result.get("department") == department
        ]
        
        # ==============================================
        # LOW CONFIDENCE FILTER
        # ==============================================

        all_semantic_results = [
            result
            for result in all_semantic_results
            if result.get("similarity_score",
                          0
            ) > 0.45
        ]

        if not all_semantic_results:
            logger.warning("No retrieval results found")
            return []
        
        # ==================================================
        # STEP 6: BM25 BUILD
        # ==================================================
        department_chunks = [
            result
            for result in all_semantic_results
            if result.get("department") == department
        ]

        self.bm25.build(department_chunks)

        # ==================================================
        # STEP 7: BM25 SEARCH
        # ==================================================
        bm25_results = self.bm25.search(
            retrieval_query,
            top_k=top_k
        )

        # ==================================================
        # STEP 8: HYBRID FUSION
        # ==================================================
        final_results = HybridFusion.fuse(
            all_semantic_results,
            bm25_results
        )

        # ==================================================
        # STEP 9: METADATA BOOSTING
        # ==================================================
        final_results = MetadataRanker.boost(final_results)

        # ==================================================
        # STEP 10: CROSS ENCODER RERANKING
        # ==================================================
        
        reranked_results = self.reranker.rerank(
           retrieval_query,
           final_results,
           top_k=3)
        
        query_terms = set(retrieval_query.lower().split())
        reranked_results.sort(
            key=lambda x: (
                len(query_terms.intersection(
                    set(x.get(
                        "text",
                        "").lower().split()
                    ))
                ),
                x.get("rerank_score", 0)
            ),
            reverse=True
        )
        
        print("\n===== RERANKED RESULTS =====\n")

        for idx, result in enumerate(reranked_results):
            
            print(
                f"{idx+1}. "
                f"Page: {result.get('page_number')} | "
                f"Score: "
                f"{round(result.get('rerank_score', 0), 4)}"
            )

            print(
                result.get(
                "text",
                ""
                )[:1200]
            )

            print()
        
        # ==================================================
        # STEP 11: REMOVE DUPLICATES
        # ==================================================
        unique_results = []
        seen_texts = set()

        for result in reranked_results:
            text_preview = result["text"][:150].strip().lower()

            if text_preview in seen_texts:
                continue

            seen_texts.add(text_preview)
            unique_results.append(result)

        return unique_results

    # ======================================================
    # CLOSE
    # ======================================================
    def close(self):
        self.repository.close()