from fastapi import FastAPI

from backend.api.routes.chat_routes import (
    router as chat_router
)

from fastapi.middleware.cors import (
    CORSMiddleware
)

from backend.api.routes.session_routes import (
    router as session_router
)


# ==========================================================
# FASTAPI APPLICATION
# ==========================================================

app = FastAPI(

    title="Enterprise RAG API",

    version="1.0.0"
)

app.add_middleware(

    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)

# ==========================================================
# ROUTERS
# ==========================================================

app.include_router(
    session_router
)

app.include_router(
    chat_router
)

# ==========================================================
# HEALTH CHECK
# ==========================================================

@app.get("/health")

def health_check():

    return {

        "status": "healthy"
    }