from sentence_transformers import (
    SentenceTransformer
)

from backend.utils.logger import logger


# ==========================================================
# EMBEDDING MODEL
# ==========================================================

class EmbeddingModel:

    """
    Local embedding model loader.

    Generates semantic embeddings for:
    - chunks
    - queries
    """

    def __init__(self):

        logger.info(
            "Loading embedding model..."
        )

        # ==================================================
        # LIGHTWEIGHT LOCAL MODEL
        # ==================================================

        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

    # ======================================================
    # GENERATE EMBEDDINGS
    # ======================================================

    def encode(self, texts):

        if isinstance(texts, str):

            texts = [texts]

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True
        )

        return embeddings