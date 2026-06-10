from backend.database.mysql_manager import (
    MySQLManager
)

from backend.utils.logger import logger


# ==========================================================
# DOCUMENT REPOSITORY
# ==========================================================

class DocumentRepository:

    """
    Handles:
    - department management
    - document storage
    - chunk metadata storage
    """

    def __init__(self):

        self.db = MySQLManager()

        self.db.connect()
        
    def get_all_chunks(self):
        
        query = """
        SELECT 
        c.chunk_text AS text,
        c.page_number,
        d.document_name,
        dep.department_name AS department
        
        FROM chunks c
        
        JOIN documents d
        ON c.document_id = d.document_id
        
        JOIN departments dep
        ON d.department_id = dep.department_id
        """

        return self.db.fetch_all(query)

    # ======================================================
    # CREATE DEPARTMENT
    # ======================================================

    def create_department(
        self,
        department_name
    ):

        enhanced_query = """

        INSERT IGNORE INTO departments (
            department_name
        )

        VALUES (%s)

        """

        self.db.execute(
            enhanced_query,
            (department_name,)
        )

        logger.info(
            f"Department created: "
            f"{department_name}"
        )

    # ======================================================
    # GET DEPARTMENT ID
    # ======================================================

    def get_department_id(
        self,
        department_name
    ):

        enhanced_query = """

        SELECT department_id

        FROM departments

        WHERE department_name = %s

        """

        result = self.db.fetch_all(
            enhanced_query,
            (department_name,)
        )

        if result:

            return result[0][
                "department_id"
            ]

        return None

    # ======================================================
    # CREATE DOCUMENT
    # ======================================================

    def create_document(
        self,
        department_name,
        document_name
    ):

        department_id = (
            self.get_department_id(
                department_name
            )
        )

        enhanced_query = """

        INSERT INTO documents (

            department_id,
            document_name

        )

        VALUES (%s, %s)

        """

        cursor = self.db.execute(

            enhanced_query,

            (
                department_id,
                document_name
            )
        )

        logger.info(
            f"Document stored: "
            f"{document_name}"
        )

        return cursor.lastrowid

    # ======================================================
    # STORE CHUNKS
    # ======================================================

    def store_chunks(
        self,
        document_id,
        chunks
    ):

        enhanced_query = """

        INSERT INTO chunks (

            chunk_id,
            document_id,
            page_number,
            chunk_text,
            vector_index_id

        )

        VALUES (%s, %s, %s, %s, %s)

        """

        for idx, chunk in enumerate(chunks):

            values = (

                chunk["chunk_id"],

                document_id,

                chunk["page_number"],

                chunk["text"],

                idx
            )

            self.db.execute(
                enhanced_query,
                values
            )

        logger.info(
            f"Stored {len(chunks)} chunks"
        )

    # ======================================================
    # GET CHUNKS BY DEPARTMENT
    # ======================================================

    def get_chunks_by_department(
        self,
        department_name
    ):

        enhanced_query = """

        SELECT c.*

        FROM chunks c

        JOIN documents d
        ON c.document_id = d.document_id

        JOIN departments dep
        ON d.department_id =
        dep.department_id

        WHERE dep.department_name = %s

        """

        return self.db.fetch_all(
            enhanced_query,
            (department_name,)
        )

    # ======================================================
    # CLOSE
    # ======================================================

    def close(self):

        self.db.close()