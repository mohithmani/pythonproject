import asyncio
import logging
import time
from config.settings import (
    GROQ_API_KEY,
    GROQ_MODEL,
    GROQ_MAX_TOKENS,
    GROQ_CHAT_MAX_TOKENS,
    GROQ_RATE_LIMIT_SEC,
    MAX_CONTEXT_CHARS,
)
logger = logging.getLogger("scholarship.ai")
try:
    from groq import Groq
    if GROQ_API_KEY:
        _groq_client = Groq(api_key=GROQ_API_KEY)
        GROQ_OK = True
        logger.info("✅ Groq AI ready  (model: %s)", GROQ_MODEL)
    else:
        _groq_client = None
        GROQ_OK = False
        logger.warning("❌ GROQ_API_KEY not set")
except Exception as exc:
    _groq_client = None
    GROQ_OK = False
    logger.warning("❌ Groq not available: %s", exc)
_last_call_at: float = 0.0
async def _wait_for_rate_limit() -> None:
    global _last_call_at
    try:
        wait = GROQ_RATE_LIMIT_SEC - (time.time() - _last_call_at)
        if wait > 0:
            await asyncio.sleep(wait)
    except Exception:
        pass
    _last_call_at = time.time()
async def ai_summary(context: str, query: str) -> str:
    if not GROQ_OK or _groq_client is None:
        return (
            "AI summary unavailable. "
            "Please check the trusted links above for full details."
        )
    await _wait_for_rate_limit()
    prompt = f"""You are a scholarship advisor for Indian students.

Based on the following content from trusted government/education websites,
answer this query: "{query}"

CONTENT:
{context[:MAX_CONTEXT_CHARS]}

Provide a structured summary with:
1. **Scholarship Name & Provider**
2. **Eligibility** (who can apply)
3. **Amount** (money given)
4. **Deadline** (last date)
5. **How to Apply** (website/steps)
6. **Documents Required**
7. **Helpline** (if available)

If specific information is not found in the content, say "Not mentioned in source."
Keep the answer clear and useful for Indian students."""

    try:
        resp = _groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=GROQ_MAX_TOKENS,
            temperature=0.3,
        )
        return resp.choices[0].message.content
    except Exception as exc:
        logger.error("Groq API error (summary): %s", exc)
        if "rate_limit" in str(exc).lower() or "429" in str(exc):
            return "Too many AI requests — please wait 1 minute and try again."
        return (
            "AI summary unavailable. "
            "Please check the trusted links above for full details."
        )
async def ai_chat(message: str, context: str = "") -> str:
    if not GROQ_OK or _groq_client is None:
        raise RuntimeError("Groq AI not available")
    await _wait_for_rate_limit()
    messages = []
    if context:
        messages.append(
            {"role": "system", "content": f"Context about scholarships:\n{context[:2_000]}"}
        )
    messages.append({"role": "user", "content": message})
    resp = _groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        max_tokens=GROQ_CHAT_MAX_TOKENS,
        temperature=0.5,
    )
    return resp.choices[0].message.content