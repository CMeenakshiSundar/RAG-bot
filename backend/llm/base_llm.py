from abc import ABC, abstractmethod


# ==========================================================
# BASE LLM INTERFACE
# ==========================================================

class BaseLLM(ABC):

    """
    Abstract base class for all LLM providers.

    Any future provider must implement:
    - generate()
    """

    @abstractmethod
    def generate(self, prompt: str) -> str:
        pass