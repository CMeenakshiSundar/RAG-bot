from fastapi import FastAPI

from fastapi.middleware.cors import (
    CORSMiddleware
)

from backend.api.routes.chat_routes import (
    router as chat_router
)

from backend.api.routes.session_routes import (
    router as session_router
)

from backend.utils.config import (
    APP_TITLE,
    VERSION
)

# ==========================================================
# FASTAPI APP
# ==========================================================

app = FastAPI(

    title=APP_TITLE,

    version=VERSION
)

# ==========================================================
# CORS
# ==========================================================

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

app.include_router(chat_router)

app.include_router(session_router)

# ==========================================================
# ROOT ENDPOINT
# ==========================================================

@app.get("/")

def root():

    return {

        "message":
        "Enterprise RAG API Running"
    }