import requests

from backend.llm.base_llm import BaseLLM

from backend.utils.config import (
    OLLAMA_MODEL,
    OLLAMA_URL
)

from backend.utils.logger import logger


# ==========================================================
# OLLAMA LLM IMPLEMENTATION
# ==========================================================

class OllamaLLM(BaseLLM):

    def __init__(self):

        self.model = OLLAMA_MODEL
        self.url = OLLAMA_URL
        
        logger.info(
            f"Using Ollama model: {self.model}"
        )

    # ======================================================
    # GENERATE RESPONSE
    # ======================================================

    def generate(self, prompt: str) -> str:

        try:

            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": 512,
                    "temperature": 0.2
                }
            }

            response = requests.post(
                self.url,
                json=payload,
                timeout=300
            )

            # ==================================================
            # HANDLE HTTP ERRORS
            # ==================================================

            response.raise_for_status()

            data = response.json()

            if "response" not in data:

                logger.error(
                    "Invalid Ollama response format"
                )

                return "LLM response parsing failed."

            return data["response"].strip()

        except requests.exceptions.ConnectionError:

            logger.error(
                f"Could not connect to Ollama server at {self.url}."
            )

            logger.error(
                "Make sure Ollama is running. Start it with: ollama serve"
            )

            return (
                "ERROR: Ollama server not running. Start it with `ollama serve`."
            )

        except requests.exceptions.Timeout:

            logger.error(
                "Ollama request timed out."
            )

            return (
                "ERROR: LLM request timeout."
            )

        except requests.exceptions.HTTPError as e:

            logger.error(
                f"HTTP Error: {str(e)}"
            )

            return (
                "ERROR: Ollama HTTP failure."
            )

        except Exception as e:

            logger.error(
                f"Unexpected LLM error: {str(e)}"
            )

            return (
                "ERROR: Unexpected Ollama failure."
            )