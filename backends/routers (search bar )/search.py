import asyncio
import logging
import time
from typing import List
from fastapi import APIRouter, HTTPException
from config.settings import MAX_LINKS_RETURNED, MAX_PAGES_TO_SCRAPE, MAX_CONTEXT_CHARS
from config.database import MONGO_OK, CHROMA_OK, db
from models import SearchRequest, AnalyseRequest
from services.search import ddgs_search
from services.scraper import scrape, store_vectors
from services.ai import ai_summary
from utils import is_trusted, chunk_text
logger = logging.getLogger("scholarship.router.search")
router = APIRouter(tags=["Search"])
@router.post("/search")
async def search(req: SearchRequest):
    query = req.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query is empty")
    raw_results = await ddgs_search(query)
    links: List[dict] = []
    for r in raw_results:
        href = r.get("href") or r.get("url", "")
        title = r.get("title", href)
        snippet = r.get("body") or r.get("snippet", "")
        if href:
            links.append({
                "url": href,
                "title": title,
                "snippet": snippet,
                "trusted": is_trusted(href),
            })
    trusted_links = [l for l in links if l["trusted"]]
    other_links = [l for l in links if not l["trusted"]]
    to_scrape = (trusted_links + other_links)[:MAX_PAGES_TO_SCRAPE]

    scraped_texts = await asyncio.gather(*[scrape(l["url"]) for l in to_scrape])
    all_chunks: List[str] = []
    for url_info, text in zip(to_scrape, scraped_texts):
        if text:
            chunks = chunk_text(text)
            store_vectors(url_info["url"], chunks)
            all_chunks.extend(chunks[:3])
    if not all_chunks:
        all_chunks = [l["snippet"] for l in links[:5] if l["snippet"]]
    context = " ".join(all_chunks)[:MAX_CONTEXT_CHARS]
    summary = await ai_summary(context, query)
    if MONGO_OK and db is not None:
        try:
            db.searches.insert_one({
                "query": query,
                "results": len(links),
                "time": time.time(),
                "user_id": req.user_id,
            })
        except Exception as exc:
            logger.warning("MongoDB insert failed: %s", exc)
    return {
        "query": query,
        "links": links[:MAX_LINKS_RETURNED],
        "summary": summary,
        "mongo": MONGO_OK,
        "vectors": CHROMA_OK,
    }
@router.post("/analyse")
async def analyse(req: AnalyseRequest):
    text = await scrape(req.url)
    if not text:
        raise HTTPException(status_code=422, detail="Could not scrape that page.")
    summary = await ai_summary(text[:MAX_CONTEXT_CHARS], req.query or "scholarship details")
    return {"url": req.url, "summary": summary}