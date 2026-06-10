import mysql.connector

from mysql.connector import Error

from backend.utils.logger import logger

import os

from dotenv import load_dotenv

load_dotenv()

# ==========================================================
# MYSQL MANAGER
# ==========================================================

class MySQLManager:

    """
    Handles:
    - MySQL connections
    - query execution
    - transaction management
    """

    def __init__(self):

        self.connection = None

    # ======================================================
    # CONNECT
    # ======================================================

    def connect(self):

        try:

            self.connection = (
                mysql.connector.connect(

                    host=os.getenv("MYSQL_HOST", "localhost"),

                    user=os.getenv("MYSQL_USER", "root"),

                    password=os.getenv("MYSQL_PASSWORD", "PASSWORD"),

                    database=os.getenv("MYSQL_DATABASE", "enterprise_rag"),

                    port=int(os.getenv("MYSQL_PORT", 3306))
                )
            )

            if self.connection.is_connected():

                logger.info(
                    "MySQL connected successfully"
                )

        except Error as e:

            logger.error(
                f"MySQL Connection Error: {e}"
            )

            logger.warning(
                "Continuing without database - please start MySQL service"
            )

            self.connection = None

    # ======================================================
    # EXECUTE query
    # ======================================================

    def execute(
        self,
        query,
        values=None
    ):

        if not self.connection:

            logger.warning(
                "Database not connected - skipping query execution"
            )

            return None

        cursor = (
            self.connection.cursor(
                dictionary=True
            )
        )

        if values:

            cursor.execute(
                query,
                values
            )

        else:

            cursor.execute(query)

        # ==========================================
        # COMMIT ONLY FOR WRITE OPERATIONS
        # ==========================================

        if not query.strip().lower().startswith(
            "select"
        ):

            self.connection.commit()

        return cursor

    # ======================================================
    # FETCH ALL
    # ======================================================

    def fetch_all(
        self,
        query,
        values=None
    ):

        cursor = self.execute(
            query,
            values
        )

        if not cursor:

            return []

        results = cursor.fetchall()

        cursor.close()

        return results

    # ======================================================
    # CLOSE
    # ======================================================

    def close(self):

        if (

            self.connection
            and
            self.connection.is_connected()

        ):

            self.connection.close()

            logger.info(
                "MySQL connection closed"
            )