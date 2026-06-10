from backend.utils.config import LLM_PROVIDER

from backend.utils.logger import logger

from backend.llm.ollama_llm import OllamaLLM


# ==========================================================
# LLM FACTORY
# ==========================================================

class LLMFactory:

    """
    Factory class for loading LLM providers.
    """

    @staticmethod
    def get_llm():

        provider = LLM_PROVIDER.lower()

        logger.info(
            f"Initializing LLM provider: {provider}"
        )

        # ==================================================
        # OLLAMA
        # ==================================================

        if provider == "ollama":

            return OllamaLLM()

        # ==================================================
        # FUTURE PROVIDERS (PLACEHOLDERS)
        # ==================================================

        # elif provider == "watsonx":
        #     return WatsonxLLM()

        # elif provider == "openai":
        #     return OpenAILLM()

        # elif provider == "azure_openai":
        #     return AzureOpenAILLM(
        
        # ==================================================
        # INVALID PROVIDER
        # ==================================================

        raise ValueError(
            f"Unsupported LLM provider: {provider}"
        )