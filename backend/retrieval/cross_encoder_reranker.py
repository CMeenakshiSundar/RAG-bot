from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

import torch

from backend.utils.logger import logger


# ==========================================================
# CROSS ENCODER RERANKER
# ==========================================================

class CrossEncoderReranker:

    """
    Local cross-encoder reranker.

    Improves retrieval precision
    by deeply comparing:
    - enhanced_query
    - retrieved chunks
    """

    def __init__(self):

        logger.info(
            "Loading cross-encoder reranker..."
        )

        self.tokenizer = (
            AutoTokenizer.from_pretrained(
                "BAAI/bge-reranker-base"
            )
        )

        self.model = (
            AutoModelForSequenceClassification
            .from_pretrained(
                "BAAI/bge-reranker-base"
            )
        )

        self.model.eval()

        logger.info(
            "Cross-encoder loaded successfully"
        )

    # ======================================================
    # RERANK
    # ======================================================

    def rerank(
        self,
        enhanced_query,
        chunks,
        top_k=3
    ):

        if not chunks:

            return []

        # ==============================================
        # CREATE enhanced_query-CHUNK PAIRS
        # ==============================================

        pairs = [

            (
                enhanced_query,
                chunk["text"]
            )

            for chunk in chunks
        ]

        # ==============================================
        # TOKENIZE
        # ==============================================

        inputs = self.tokenizer(

            pairs,

            padding=True,

            truncation=True,

            return_tensors="pt"

        )

        # ==============================================
        # INFERENCE
        # ==============================================

        with torch.no_grad():

            scores = (
                self.model(
                    **inputs
                ).logits.squeeze()
            )

        # ==============================================
        # ATTACH SCORES
        # ==============================================

        scored_chunks = []

        for chunk, score in zip(
            chunks,
            scores
        ):

            chunk["rerank_score"] = (
                float(score)
            )

            scored_chunks.append(chunk)

        # ==============================================
        # SORT
        # ==============================================

        scored_chunks.sort(

            key=lambda x:
            x["rerank_score"],

            reverse=True
        )

        return scored_chunks[:top_k]