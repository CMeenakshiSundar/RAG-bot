import re

from backend.utils.logger import logger

from backend.utils.config import (
    ENABLE_PII_MASKING
)


# ==========================================================
# PII MASKER
# ==========================================================

class PIIMasker:

    """
    Regex-based PII masking layer.

    Used before sending content to LLM.
    """

    # ======================================================
    # PATTERNS
    # ======================================================

    PHONE_PATTERN = (
        r"\b(?:\+91[-\s]?)?[6-9]\d{9}\b"
    )

    EMAIL_PATTERN = (
        r"\b[A-Za-z0-9._%+-]+"
        r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    )

    PAN_PATTERN = (
        r"\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b"
    )

    AADHAAR_PATTERN = (
        r"\b\d{4}\s\d{4}\s\d{4}\b"
    )

    ACCOUNT_PATTERN = (
        r"\b\d{9,18}\b"
    )

    EMPLOYEE_ID_PATTERN = (
        r"\bEMP\d{3,10}\b"
    )

    # ======================================================
    # MASK TEXT
    # ======================================================

    @classmethod
    def mask(cls, text: str) -> str:

        if not ENABLE_PII_MASKING:

            return text

        original_text = text

        # ==================================================
        # PHONE NUMBERS
        # ==================================================

        text = re.sub(
            cls.PHONE_PATTERN,
            "[PHONE_MASKED]",
            text
        )

        # ==================================================
        # EMAILS
        # ==================================================

        text = re.sub(
            cls.EMAIL_PATTERN,
            "[EMAIL_MASKED]",
            text
        )

        # ==================================================
        # PAN NUMBERS
        # ==================================================

        text = re.sub(
            cls.PAN_PATTERN,
            "[PAN_MASKED]",
            text
        )

        # ==================================================
        # AADHAAR
        # ==================================================

        text = re.sub(
            cls.AADHAAR_PATTERN,
            "[AADHAAR_MASKED]",
            text
        )

        # ==================================================
        # ACCOUNT NUMBERS
        # ==================================================

        text = re.sub(
            cls.ACCOUNT_PATTERN,
            "[ACCOUNT_MASKED]",
            text
        )

        # ==================================================
        # EMPLOYEE IDS
        # ==================================================

        text = re.sub(
            cls.EMPLOYEE_ID_PATTERN,
            "[EMPLOYEE_ID_MASKED]",
            text
        )

        # ==================================================
        # LOG IF CHANGES HAPPENED
        # ==================================================

        if text != original_text:

            logger.warning(
                "PII detected and masked"
            )

        return text