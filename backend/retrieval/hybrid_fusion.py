# ==========================================================
# RECIPROCAL RANK FUSION
# ==========================================================

class HybridFusion:

    """
    Combines semantic +
    keyword retrieval
    using Reciprocal Rank Fusion.
    """

    @staticmethod
    def fuse(

        semantic_results,

        bm25_results,

        k=60
    ):

        combined_scores = {}

        # ==============================================
        # SEMANTIC RESULTS
        # ==============================================

        for rank, result in enumerate(

            semantic_results,

            start=1
        ):

            chunk_id = result["chunk_id"]

            score = 1 / (k + rank)

            combined_scores.setdefault(

                chunk_id,

                {
                    "score": 0,
                    "result": result
                }
            )

            combined_scores[chunk_id][
                "score"
            ] += score

        # ==============================================
        # BM25 RESULTS
        # ==============================================

        for rank, result in enumerate(

            bm25_results,

            start=1
        ):

            chunk_id = result["chunk_id"]

            score = 1 / (k + rank)

            combined_scores.setdefault(

                chunk_id,

                {
                    "score": 0,
                    "result": result
                }
            )

            combined_scores[chunk_id][
                "score"
            ] += score

        # ==============================================
        # SORT RESULTS
        # ==============================================

        fused_results = sorted(

            combined_scores.values(),

            key=lambda x: x["score"],

            reverse=True
        )

        return [

            item["result"]

            for item in fused_results
        ]