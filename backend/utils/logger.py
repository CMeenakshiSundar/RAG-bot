import logging
import colorlog


# ==========================================================
# LOGGER CONFIGURATION
# ==========================================================

def setup_logger(name: str = "rag_chatbot"):

    logger = logging.getLogger(name)

    logger.setLevel(logging.INFO)

    # Prevent duplicate logs
    if logger.handlers:
        return logger

    # ======================================================
    # COLORED FORMATTER
    # ======================================================

    formatter = colorlog.ColoredFormatter(
        "%(log_color)s"
        "[%(levelname)s] "
        "%(asctime)s | "
        "%(message)s",
        datefmt="%H:%M:%S",
        log_colors={
            "DEBUG": "cyan",
            "INFO": "green",
            "WARNING": "yellow",
            "ERROR": "red",
            "CRITICAL": "bold_red",
        }
    )

    # ======================================================
    # STREAM HANDLER
    # ======================================================

    handler = logging.StreamHandler()

    handler.setFormatter(formatter)

    logger.addHandler(handler)

    return logger


# ==========================================================
# GLOBAL LOGGER
# ==========================================================

logger = setup_logger()