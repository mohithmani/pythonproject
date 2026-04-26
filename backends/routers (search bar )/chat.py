from fastapi import APIRouter, HTTPException
from models import ChatRequest
from services.ai import ai_chat, GROQ_OK
router = APIRouter(tags=["Chat"])
@router.post("/chat")
async def chat(req: ChatRequest):
    if not GROQ_OK:
        raise HTTPException(status_code=503, detail="AI not available")
    try:
        reply = await ai_chat(req.message, req.context or "")
        return {"reply": reply}
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))