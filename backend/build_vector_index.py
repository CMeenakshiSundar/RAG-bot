import os

from backend.indexing.pdf_processor import (
    PDFProcessor
)

from backend.chunking.semantic_chunker import (
    SemanticChunker
)

from backend.embeddings.embedding_model import (
    EmbeddingModel
)

from backend.security.pii_masker import (
    PIIMasker
)

from backend.embeddings.faiss_index import (
    FAISSIndex
)

from backend.database.document_repository import (
    DocumentRepository
)

from backend.utils.logger import logger

# ==========================================================
# BUILD MULTI-SUBJECT VECTOR INDEX
# ==========================================================

def main():

    logger.info(
        "Starting multi-subject ingestion..."
    )

    # ======================================================
    # DATA FOLDER
    # ======================================================

    DATA_FOLDER = "backend/data"

    all_chunks = []

    # ======================================================
    # LOOP SUBJECT FOLDERS
    # ======================================================

    for subject_name in os.listdir(DATA_FOLDER):

        subject_path = os.path.join(

            DATA_FOLDER,

            subject_name
        )

        # ==================================================
        # SKIP NON-FOLDERS
        # ==================================================

        if not os.path.isdir(
            subject_path
        ):

            continue

        logger.info(

            f"Ingesting subject: "
            f"{subject_name}"
        )

        # ==================================================
        # LOOP PDFs
        # ==================================================

        for file_name in os.listdir(
            subject_path
        ):

            if not file_name.endswith(
                ".pdf"
            ):

                continue

            pdf_path = os.path.join(

                subject_path,

                file_name
            )

            logger.info(

                f"Processing PDF: "
                f"{file_name}"
            )

            # ==============================================
            # EXTRACT PAGES
            # ==============================================

            pages = (
                PDFProcessor.extract_pages(
                    pdf_path
                )
            )
            
            for page in pages:
                page["text"] = PIIMasker.mask(
                    page["text"]
                )

            # ==============================================
            # CREATE CHUNKS
            # ==============================================

            chunks = SemanticChunker.split_into_chunks(pages)
            
            # ======================================================
            # STORE INTO MYSQL
            # ======================================================

            document_name = os.path.basename(pdf_path)
            
            for chunk in chunks:
                chunk["department"] = (
                    subject_name
                )
                chunk["document_name"] = (
                    document_name
                )

            repository = DocumentRepository()

            repository.create_department(subject_name)

            document_id = repository.create_document(
                subject_name,
                file_name
            )

            repository.store_chunks(
                document_id,
                chunks
            )

            # ==============================================
            # ADD METADATA
            # ==============================================

            for idx, chunk in enumerate(chunks):

                chunk["department"] = (
                    subject_name
                )

                chunk["source_file"] = (
                    file_name
                )

                chunk["chunk_id"] = (

                    f"{subject_name}_"
                    f"{idx}"
                )

                all_chunks.append(
                    chunk
                )

    # ======================================================
    # CHUNK COUNT
    # ======================================================

    logger.info(
        f"Total chunks: "
        f"{len(all_chunks)}"
    )

    # ======================================================
    # LOAD EMBEDDING MODEL
    # ======================================================

    embedding_model = (
        EmbeddingModel()
    )

    # ======================================================
    # GENERATE EMBEDDINGS
    # ======================================================

    texts = [

        chunk["text"]

        for chunk in all_chunks
    ]

    embeddings = (
        embedding_model.encode(
            texts
        )
    )

    logger.info(
        "Embeddings generated successfully"
    )

    # ======================================================
    # BUILD FAISS INDEX
    # ======================================================

    faiss_db = FAISSIndex()

    faiss_db.build_index(

        embeddings,

        all_chunks
    )

    # ======================================================
    # SAVE INDEX
    # ======================================================

    faiss_db.save()

# ==========================================================
# ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    main()