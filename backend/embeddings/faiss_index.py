import os
import faiss
import pickle
import numpy as np

from backend.utils.logger import logger


# ==========================================================
# FAISS VECTOR INDEX
# ==========================================================

class FAISSIndex:

    """
    Handles:
    - vector storage
    - FAISS indexing
    - vector retrieval
    """

    def __init__(self):

        self.index = None

        self.chunk_metadata = []

    # ======================================================
    # BUILD VECTOR INDEX
    # ======================================================

    def build_index(
        self,
        embeddings,
        chunks
    ):

        logger.info(
            "Building FAISS vector index..."
        )

        # ==================================================
        # NORMALIZE EMBEDDINGS
        # ==================================================

        embeddings = np.array(
            embeddings,
            dtype=np.float32
        )

        faiss.normalize_L2(
            embeddings
        )

        dimension = embeddings.shape[1]

        # ==================================================
        # COSINE SIMILARITY INDEX
        # ==================================================

        self.index = faiss.IndexFlatIP(
            dimension
        )

        self.index.add(
            embeddings
        )

        self.chunk_metadata = chunks

        logger.info(
            f"Indexed {len(chunks)} chunks"
        )

    # ======================================================
    # SAVE INDEX
    # ======================================================

    def save(
        self,
        path="generated_index/faiss"
    ):

        os.makedirs(
            path,
            exist_ok=True
        )

        # ==================================================
        # SAVE FAISS INDEX
        # ==================================================

        faiss.write_index(

            self.index,

            os.path.join(
                path,
                "semantic.index"
            )
        )

        # ==================================================
        # SAVE METADATA
        # ==================================================

        with open(

            os.path.join(
                path,
                "chunk_metadata.pkl"
            ),

            "wb"

        ) as f:

            pickle.dump(
                self.chunk_metadata,
                f
            )

        logger.info(
            "FAISS index saved successfully"
        )

    # ======================================================
    # LOAD INDEX
    # ======================================================

    def load(
        self,
        path="generated_index/faiss"
    ):

        self.index = faiss.read_index(

            os.path.join(
                path,
                "semantic.index"
            )
        )

        with open(

            os.path.join(
                path,
                "chunk_metadata.pkl"
            ),

            "rb"

        ) as f:

            self.chunk_metadata = (
                pickle.load(f)
            )

    # ======================================================
    # SEARCH
    # ======================================================

    def search(
        self,
        query_embedding,
        top_k=5,
        similarity_threshold=0.35
    ):

        # ==================================================
        # NORMALIZE QUERY EMBEDDING
        # ==================================================

        query_embedding = np.array(
            query_embedding,
            dtype=np.float32
        )

        faiss.normalize_L2(
            query_embedding
        )

        # ==================================================
        # SEARCH
        # ==================================================

        similarities, indices = self.index.search(
            query_embedding,
            top_k
        )

        results = []

        # ==================================================
        # PROCESS RESULTS
        # ==================================================

        for i, idx in enumerate(indices[0]):

            # ==============================================
            # INVALID INDEX
            # ==============================================

            if idx == -1:

                continue

            if idx >= len(
                self.chunk_metadata
            ):

                continue

            similarity_score = float(
                similarities[0][i]
            )

            # ==============================================
            # FILTER VERY WEAK MATCHES
            # ==============================================

            if similarity_score < similarity_threshold:

                continue

            chunk = dict(
                self.chunk_metadata[idx]
            )

            chunk["similarity_score"] = (
                similarity_score
            )

            results.append(chunk)

        return results