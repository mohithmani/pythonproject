import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config.database import MONGO_OK, CHROMA_OK
from services.search import DDGS_OK
from services.scraper import BS4_OK, PDF_OK
from services.ai import GROQ_OK
from routers.auth import PASSLIB_OK, JOSE_OK, GOOGLE_AUTH_OK
from routers import search as search_router
from routers import chat as chat_router
from routers import auth as auth_router
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter  
    LC_OK = True
except ImportError:
    LC_OK = False
logging.basicConfig(level=logging.INFO)
app = FastAPI(title="AI Scholarship Finder", version="3.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(search_router.router)
app.include_router(chat_router.router)
app.include_router(auth_router.router)
@app.get("/health", tags=["Meta"])
async def health():
    return {
        "status": "ok",
        "mongo": MONGO_OK,
        "chromadb": CHROMA_OK,
        "bs4": BS4_OK,
        "langchain": LC_OK,
        "pdfplumber": PDF_OK,
        "passlib": PASSLIB_OK,
        "python_jose": JOSE_OK,
        "google_auth": GOOGLE_AUTH_OK,
        "groq": GROQ_OK,
        "ddgs": DDGS_OK,
    }
