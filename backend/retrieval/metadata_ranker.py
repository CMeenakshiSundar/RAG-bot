from datetime import datetime


# ==========================================================
# METADATA RANKER
# ==========================================================

class MetadataRanker:

    """
    Applies metadata-aware
    score boosting.
    """

    @staticmethod
    def boost(

        results
    ):

        boosted_results = []

        current_year = (
            datetime.now().year
        )

        for result in results:

            score = result.get(
                "rerank_score",
                0
            )

            # ==========================================
            # RECENCY BOOST
            # ==========================================

            created_at = result.get(
                "created_at"
            )

            if created_at:

                try:

                    doc_year = int(
                        created_at[:4]
                    )

                    if (
                        current_year
                        -
                        doc_year
                    ) <= 1:

                        score += 0.15

                except:

                    pass

            # ==========================================
            # PRIORITY BOOST
            # ==========================================

            priority = result.get(
                "priority",
                0
            )

            score += (
                priority * 0.05
            )

            result["metadata_score"] = (
                score
            )

            boosted_results.append(
                result
            )

        boosted_results = sorted(

            boosted_results,

            key=lambda x: x[
                "metadata_score"
            ],

            reverse=True
        )

        return boosted_results