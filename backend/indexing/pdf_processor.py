import os
import re

import fitz

from typing import List, Dict

from backend.utils.logger import logger


# ==========================================================
# PDF PROCESSOR
# ==========================================================

class PDFProcessor:

    """
    Handles PDF extraction.

    Extracts:
    - page text
    - metadata
    - structured page objects
    """

    # ======================================================
    # EXTRACT PDF PAGES
    # ======================================================

    @staticmethod
    def extract_pages(pdf_path: str) -> List[Dict]:

        if not os.path.exists(pdf_path):
            logger.error(
                f"PDF path not found: {pdf_path}"
            )
            raise FileNotFoundError(
                f"PDF path not found: {pdf_path}"
            )

        try:

            document = fitz.open(pdf_path)

        except Exception as e:

            logger.error(
                f"Failed to open PDF: {str(e)}"
            )

            raise

        pages = []

        total_pages = len(document)

        logger.info(
            f"Total pages detected: {total_pages}"
        )

        # ==================================================
        # READ PAGE-BY-PAGE
        # ==================================================

        for page_index in range(total_pages):

            try:

                page = document[page_index]

                text = page.get_text()

                cleaned_text = re.sub(
                    r'[ \t]+',
                    ' ',
                    text
                ).strip()

                # Skip empty pages
                if not cleaned_text:

                    logger.warning(
                        f"Skipping empty page: "
                        f"{page_index + 1}"
                    )

                    continue

                page_data = {
                    "page_number": page_index + 1,
                    "text": cleaned_text
                }

                pages.append(page_data)

            except Exception as e:

                logger.error(
                    f"Error reading page "
                    f"{page_index + 1}: {str(e)}"
                )

        logger.info(
            f"Successfully extracted "
            f"{len(pages)} pages"
        )

        return pages