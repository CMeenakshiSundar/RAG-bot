from backend.database.mysql_manager import (
    MySQLManager
)

from backend.utils.logger import logger


# ==========================================================
# SCHEMA MANAGER
# ==========================================================

class SchemaManager:

    """
    Creates enterprise database schema.
    """

    def __init__(self):

        self.db = MySQLManager()

        self.db.connect()

    # ======================================================
    # CREATE TABLES
    # ======================================================

    def create_tables(self):

        logger.info(
            "Creating database schema..."
        )

        # ==================================================
        # DEPARTMENTS TABLE
        # ==================================================

        departments_table = """

        CREATE TABLE IF NOT EXISTS departments (

            department_id INT AUTO_INCREMENT
            PRIMARY KEY,

            department_name VARCHAR(100)
            UNIQUE NOT NULL

        )

        """

        self.db.execute(
            departments_table
        )

        # ==================================================
        # DOCUMENTS TABLE
        # ==================================================

        documents_table = """

        CREATE TABLE IF NOT EXISTS documents (

            document_id INT AUTO_INCREMENT
            PRIMARY KEY,

            department_id INT,

            document_name VARCHAR(255),

            upload_time TIMESTAMP
            DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (
                department_id
            )

            REFERENCES departments(
                department_id
            )

        )

        """

        self.db.execute(
            documents_table
        )

        # ==================================================
        # CHUNKS TABLE
        # ==================================================

        chunks_table = """

        CREATE TABLE IF NOT EXISTS chunks (

            chunk_id VARCHAR(100)
            PRIMARY KEY,

            document_id INT,

            page_number INT,

            chunk_text LONGTEXT,

            vector_index_id INT,

            created_at TIMESTAMP
            DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (
                document_id
            )

            REFERENCES documents(
                document_id
            )

        )

        """

        self.db.execute(
            chunks_table
        )

        # ==================================================
        # RETRIEVAL LOGS
        # ==================================================

        retrieval_logs_table = """

        CREATE TABLE IF NOT EXISTS retrieval_logs (

            log_id INT AUTO_INCREMENT
            PRIMARY KEY,

            enhanced_query_text TEXT,

            retrieved_chunks TEXT,

            response_time FLOAT,

            created_at TIMESTAMP
            DEFAULT CURRENT_TIMESTAMP

        )

        """

        self.db.execute(
            retrieval_logs_table
        )

        logger.info(
            "Database schema created successfully"
        )

    # ======================================================
    # CLOSE
    # ======================================================

    def close(self):

        self.db.close()


# ==========================================================
# ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    schema = SchemaManager()

    schema.create_tables()

    schema.close()