import re

import uuid

from typing import List, Dict

from backend.utils.logger import logger


# ==========================================================
# SEMANTIC CHUNKER
# ==========================================================

class SemanticChunker:

    """
    Splits extracted PDF pages into
    smaller semantic chunks.

    Improves:
    - retrieval precision
    - semantic search
    - grounding quality
    """

    # ======================================================
    # CLEAN TEXT
    # ======================================================

    @staticmethod
    def clean_text(text: str) -> str:

        text = re.sub(
            r"\s+",
            " ",
            text
        )

        return text.strip()

    # ======================================================
    # SPLIT INTO CHUNKS
    # ======================================================

    @staticmethod
    def split_into_chunks(
        pages: List[Dict],
        chunk_size: int = 300
    ) -> List[Dict]:

        logger.info(
            "Starting semantic chunking..."
        )

        chunks = []

        # ==================================================
        # PROCESS EACH PAGE
        # ==================================================

        for page in pages:

            page_number = page["page_number"]

            text = SemanticChunker.clean_text(
                page["text"]
            )

            # ==============================================
            # SPLIT BY SENTENCES
            # ==============================================

            sentences = re.split(
                r'(?<=[.!?])\s+',
                text
            )

            current_chunk = ""

            for sentence in sentences:

                # ==========================================
                # BUILD CHUNK
                # ==========================================

                if (
                    len(current_chunk)
                    + len(sentence)
                    < chunk_size
                ):

                    current_chunk += (
                        sentence + " "
                    )

                else:
                    chunk_text = current_chunk.strip()

                    chunks.append({

                        "chunk_id":str(uuid.uuid4()),

                        "page_number":page_number,

                        "text":chunk_text

                    })
                    
                    print(
                        f"Page {page_number} | "
                        f"Chunk Length: "
                        f"{len(current_chunk.strip())}"
                    )

                    current_chunk = (
                        sentence + " "
                    )

            # ==============================================
            # ADD REMAINING TEXT
            # ==============================================

            if current_chunk.strip():
                chunk_text = current_chunk.strip()
                chunks.append({

                    "chunk_id":str(uuid.uuid4()),

                    "page_number":page_number,
                    
                    "text":chunk_text

                })
                
                print(
                    f"Page {page_number} | "
                    f"Chunk Length: "
                    f"{len(current_chunk.strip())}"
                )

        logger.info(
            f"Total semantic chunks created: "
            f"{len(chunks)}"
        )

        return chunks