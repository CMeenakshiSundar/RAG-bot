from rank_bm25 import BM25Okapi

from backend.utils.logger import logger


# ==========================================================
# BM25 KEYWORD RETRIEVER
# ==========================================================

class BM25Retriever:

    """
    Handles:
    - keyword retrieval
    - exact term matching
    - hybrid search support
    """

    def __init__(self):

        self.bm25 = None

        self.documents = []

    # ======================================================
    # BUILD INDEX
    # ======================================================

    def build(
        self,
        chunks
    ):

        self.documents = list(
            chunks
        )

        # ==================================================
        # NORMALIZE TEXT FIELD
        # ==================================================

        tokenized_docs = []

        for chunk in self.documents:

            text = (

                chunk.get(

                    "text",

                    chunk.get(
                        "chunk_text",
                        ""
                    )
                )
            )

            tokenized_docs.append(

                text.lower().split()
            )

        self.bm25 = BM25Okapi(
            tokenized_docs
        )

    # ======================================================
    # SEARCH
    # ======================================================

    def search(
        self,
        query,
        top_k=5
    ):

        if not self.bm25:

            return []

        tokenized_query = (
            query.lower().split()
        )

        scores = self.bm25.get_scores(
            tokenized_query
        )

        ranked_indices = sorted(

            range(len(scores)),

            key=lambda i: scores[i],

            reverse=True

        )[:top_k]

        results = []

        for idx in ranked_indices:

            chunk = dict(
                self.documents[idx]
            )

            # ==============================================
            # NORMALIZE TEXT FIELD
            # ==============================================

            if "text" not in chunk:

                chunk["text"] = (

                    chunk.get(
                        "chunk_text",
                        ""
                    )
                )

            chunk["bm25_score"] = (
                float(scores[idx])
            )

            results.append(chunk)

        return results