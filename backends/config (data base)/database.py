import logging
from config.settings import MONGO_URL
logger = logging.getLogger("scholarship.database")
try:
    from pymongo import MongoClient
    _mongo_client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=2_000)
    _mongo_client.server_info()                      
    db = _mongo_client["scholarship_db"]
    MONGO_OK = True
    logger.info("ok MongoDB connected  →  %s", MONGO_URL)
except Exception as exc:
    MONGO_OK = False
    db = None
    logger.warning("not ok  MongoDB not connected: %s", exc)
try:
    import chromadb
    _chroma_client = chromadb.Client()
    chroma_collection = _chroma_client.get_or_create_collection("scholarships")
    CHROMA_OK = True
    logger.info("no ChromaDB ready")
except Exception as exc:
    CHROMA_OK = False
    chroma_collection = None
    logger.warning("not ok ChromaDB not ready: %s", exc)
