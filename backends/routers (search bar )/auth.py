import logging
from fastapi import APIRouter, HTTPException
from config.settings import JWT_SECRET, JWT_ALGO, GOOGLE_CLIENT_ID
from config.database import MONGO_OK, db
from models import RegisterRequest, LoginRequest, GoogleAuthRequest
logger = logging.getLogger("scholarship.router.auth")
router = APIRouter(prefix="/auth", tags=["Auth"])
try:
    from passlib.context import CryptContext
    _pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    PASSLIB_OK = True
except ImportError:
    PASSLIB_OK = False
    _pwd_context = None  # type: ignore
    logger.warning("passlib not installed — password hashing unavailable")
try:
    from jose import jwt as _jwt
    JOSE_OK = True
except ImportError:
    JOSE_OK = False
    logger.warning("python-jose not installed — JWT signing unavailable")
try:
    from google.oauth2 import id_token as _id_token
    from google.auth.transport import requests as _google_requests
    GOOGLE_AUTH_OK = True
except ImportError:
    GOOGLE_AUTH_OK = False
def _make_token(email: str, name: str) -> str:
    if not JOSE_OK:
        raise RuntimeError("python-jose not installed")
    return _jwt.encode({"email": email, "name": name}, JWT_SECRET, algorithm=JWT_ALGO)
@router.post("/register")
async def register(req: RegisterRequest):
    if not MONGO_OK or db is None:
        raise HTTPException(status_code=503, detail="Database not available")
    if not PASSLIB_OK:
        raise HTTPException(status_code=503, detail="Auth library not available")
    if not JOSE_OK:
        raise HTTPException(status_code=503, detail="JWT library not available")
    if db.users.find_one({"email": req.email}):
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed = _pwd_context.hash(req.password)
    db.users.insert_one({"name": req.name, "email": req.email, "password": hashed})
    token = _make_token(req.email, req.name)
    return {"token": token, "name": req.name, "email": req.email}
@router.post("/login")
async def login(req: LoginRequest):
    if not MONGO_OK or db is None:
        raise HTTPException(status_code=503, detail="Database not available")
    if not PASSLIB_OK:
        raise HTTPException(status_code=503, detail="Auth library not available")
    user = db.users.find_one({"email": req.email})
    if not user or not _pwd_context.verify(req.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = _make_token(req.email, user["name"])
    return {"token": token, "name": user["name"], "email": req.email}
@router.post("/google")
async def google_auth(req: GoogleAuthRequest):
    if not GOOGLE_AUTH_OK:
        raise HTTPException(status_code=503, detail="Google auth library not available")
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(status_code=503, detail="Google Client ID not configured")
    try:
        info = _id_token.verify_oauth2_token(
            req.token,
            _google_requests.Request(),
            GOOGLE_CLIENT_ID,
        )
        email: str = info["email"]
        name: str = info.get("name", email)
        if MONGO_OK and db is not None:
            db.users.update_one(
                {"email": email},
                {"$set": {"name": name, "google": True}},
                upsert=True,
            )
        token = _make_token(email, name)
        return {"token": token, "name": name, "email": email}
    except Exception as exc:
        raise HTTPException(status_code=401, detail=f"Google auth failed: {exc}")
