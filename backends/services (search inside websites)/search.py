import asyncio
import logging
from typing import List
from config.settings import FALLBACK_SOURCES, DDGS_NUM_RESULTS
logger = logging.getLogger("scholarship.search")
try:
    from ddgs import DDGS
    DDGS_OK = True
    logger.info("@ DDGS search ready")
except ImportError:
    DDGS_OK = False
    logger.warning("$ ddgs not installed — run: pip install ddgs")
async def ddgs_search(query: str, num: int = DDGS_NUM_RESULTS) -> List[dict]:
    
    if not DDGS_OK:
        logger.warning("ddgs unavailable — returning fallback sources")
        return FALLBACK_SOURCES

    loop = asyncio.get_event_loop()
    site_filter = (
        "site:.gov.in OR site:.ac.in OR site:.edu.in OR site:.nic.in"
    )
    filtered_query = f"{query} scholarship India {site_filter}"
    logger.info("DDGS query (filtered): %s", filtered_query)
    try:
        results: List[dict] = await loop.run_in_executor(
            None,
            lambda: list(DDGS().text(filtered_query, max_results=num)),
        )
        if results:
            logger.info("DDGS returned %d results (filtered)", len(results))
            return results
    except Exception as exc:
        logger.warning("DDGS filtered search error: %s", exc)
    broad_query = f"{query} scholarship India"
    logger.info("DDGS query (broad): %s", broad_query)
    try:
        results = await loop.run_in_executor(
            None,
            lambda: list(DDGS().text(broad_query, max_results=num)),
        )
        if results:
            logger.info("DDGS returned %d results (broad)", len(results))
            return results
    except Exception as exc:
        logger.warning("DDGS broad search error: %s", exc)
    logger.warning("DDGS returned no results — using fallback list")
    return FALLBACK_SOURCES
