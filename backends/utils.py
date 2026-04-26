
import re
import logging
from urllib.parse import urlparse
from typing import List
from config.settings import TRUSTED_TLDS, CHUNK_SIZE, CHUNK_OVERLAP
logger = logging.getLogger("scholarship.utils")
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    _LC_OK = True
except ImportError:
    _LC_OK = False
def is_trusted(url: str) -> bool:
    """Return True when the URL belongs to a government / academic TLD."""
    try:
        parsed = urlparse(url)
        return parsed.scheme == "https" and any(
            parsed.netloc.endswith(t) for t in TRUSTED_TLDS
        )
    except Exception:
        return False
def clean_text(text: str) -> str:
    """Collapse whitespace and strip non-ASCII characters."""
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\x00-\x7F]+", " ", text)
    return text.strip()
def chunk_text(
    text: str,
    size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> List[str]:
    if _LC_OK:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=size, chunk_overlap=overlap
        )
        return splitter.split_text(text)
    chunks: List[str] = []
    for i in range(0, len(text), size - overlap):
        chunks.append(text[i : i + size])
    return chunks