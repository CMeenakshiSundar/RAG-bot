import numpy as np

from backend.embeddings.embedding_model import (
    EmbeddingModel
)

from backend.utils.logger import logger


# ==========================================================
# SEMANTIC QUERY ROUTER
# ==========================================================

class QueryRouter:

    """
    Fully semantic subject router.

    No keyword hardcoding.
    No manual maintenance.
    """

    def __init__(self):

        self.embedding_model = (
            EmbeddingModel()
        )

        # ==================================================
        # SUBJECT CENTROIDS
        # ==================================================

        self.subject_centroids = {}

    # ======================================================
    # REGISTER SUBJECT EMBEDDINGS
    # ======================================================

    def register_subjects(
        self,
        subject_chunks
    ):

        """
        subject_chunks format:

        {
            "machine_learning": [...],
            "computer_networks": [...]
        }
        """

        for subject, chunks in subject_chunks.items():

            texts = [

                chunk.get("text", "")

                for chunk in chunks
            ]

            if not texts:
                continue

            embeddings = (
                self.embedding_model.encode(
                    texts
                )
            )

            centroid = np.mean(
                embeddings,
                axis=0
            )

            self.subject_centroids[
                subject
            ] = centroid

        logger.info(
            "Semantic subject routing initialized"
        )

    # ======================================================
    # ROUTE QUERY
    # ======================================================

    def route(
        self,
        query
    ):

        if not self.subject_centroids:

            logger.warning(
                "No subject centroids found"
            )

            return None

        query_embedding = (
            self.embedding_model.encode(
                query
            )
        )

        scores = {}

        for (
            subject,
            centroid

        ) in self.subject_centroids.items():

            similarity = np.dot(

                query_embedding,
                centroid

            ) / (

                np.linalg.norm(query_embedding)
                *
                np.linalg.norm(centroid)
            )

            scores[subject] = similarity

        best_subject = max(
            scores,
            key=scores.get
        )

        logger.info(
            f"Query routed to: "
            f"{best_subject}"
        )

        return best_subject