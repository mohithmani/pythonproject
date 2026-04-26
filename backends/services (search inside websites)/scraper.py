import io
import logging
from typing import List
import httpx
from config.settings import SCRAPE_TIMEOUT_SEC, MAX_SCRAPED_CHARS
from config.database import CHROMA_OK, chroma_collection
from utils import clean_text, chunk_text
logger = logging.getLogger("scholarship.scraper")
try:
    from bs4 import BeautifulSoup
    _BS4_OK = True
except ImportError:
    _BS4_OK = False
    logger.warning("bs4 not installed — falling back to raw text extraction")
try:
    import pdfplumber
    _PDF_OK = True
except ImportError:
    _PDF_OK = False
BS4_OK = _BS4_OK
PDF_OK = _PDF_OK
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
    )
}
async def scrape(url: str) -> str:
    try:
        async with httpx.AsyncClient(
            timeout=SCRAPE_TIMEOUT_SEC,
            headers=_HEADERS,
            follow_redirects=True,
        ) as client:
            resp = await client.get(url)
            content_type = resp.headers.get("content-type", "")
            if "pdf" in content_type and _PDF_OK:
                with pdfplumber.open(io.BytesIO(resp.content)) as pdf:
                    text = " ".join(
                        page.extract_text() or "" for page in pdf.pages
                    )
                return clean_text(text)
            if not _BS4_OK:
                return clean_text(resp.text[:3_000])
            soup = BeautifulSoup(resp.text, "lxml")
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()
            return clean_text(soup.get_text(separator=" "))[:MAX_SCRAPED_CHARS]
    except Exception as exc:
        logger.warning("Scrape failed for %s: %s", url, exc)
        return ""
def store_vectors(url: str, chunks: List[str]) -> None:
    #Upsert text chunks into ChromaDB keyed by URL + index.
    if not CHROMA_OK or not chunks:
        return
    try:
        ids = [f"{url}_{i}" for i in range(len(chunks))]
        chroma_collection.upsert(documents=chunks, ids=ids)
    except Exception as exc:
        logger.warning("Vector store error: %s", exc)
def vector_search(query: str, n: int = 5) -> List[str]:
    #Return the *n* most relevant stored chunks for *query*
    if not CHROMA_OK:
        return []
    try:
        res = chroma_collection.query(query_texts=[query], n_results=n)
        return res["documents"][0] if res["documents"] else []
    except Exception:
        return []