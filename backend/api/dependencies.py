from backend.llm.llm_factory import (
    LLMFactory
)

from backend.services.enterprise_retrieval_service import (
    EnterpriseRetrievalService
)

# ==========================================================
# LOAD LLM
# ==========================================================

llm = LLMFactory.get_llm()

# ==========================================================
# LOAD SEARCH ENGINE
# ==========================================================

search_engine = (

    EnterpriseRetrievalService(
        llm
    )
)