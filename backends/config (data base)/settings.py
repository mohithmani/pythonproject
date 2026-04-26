import os
from dotenv import load_dotenv
load_dotenv()
JWT_SECRET: str = os.getenv("JWT_SECRET", "fallback_secret_key_change_this")
JWT_ALGO: str = "HS256"
GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "")
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
MONGO_URL: str = os.getenv("MONGO_URL", "mongodb://localhost:27017/")
SCRAPE_TIMEOUT_SEC: int = 12
GROQ_RATE_LIMIT_SEC: float = 2.0          
GROQ_MAX_TOKENS: int = 1_000
GROQ_CHAT_MAX_TOKENS: int = 600
GROQ_MODEL: str = "llama-3.3-70b-versatile"
CHUNK_SIZE: int = 800
CHUNK_OVERLAP: int = 100
MAX_CONTEXT_CHARS: int = 4_000
MAX_SCRAPED_CHARS: int = 6_000
DDGS_NUM_RESULTS: int = 10
MAX_LINKS_RETURNED: int = 8
MAX_PAGES_TO_SCRAPE: int = 3
TRUSTED_TLDS: tuple = (
    ".gov.in", ".ac.in", ".edu.in", ".gov",
    ".edu", ".nic.in", ".org.in",
)
FALLBACK_SOURCES: list[dict] = [
    {
        "title": "National Scholarship Portal (NSP)",
        "href": "https://scholarships.gov.in",
        "body": "Central government portal for all national scholarships.",
    },
    {
        "title": "UGC Scholarships",
        "href": "https://www.ugc.ac.in/scholarshipandfelloswhip/",
        "body": "University Grants Commission scholarship and fellowship list.",
    },
    {
        "title": "AICTE Scholarships",
        "href": "https://www.aicte-india.org/bureaus/development/scholarship",
        "body": "AICTE schemes for students in technical education.",
    },
    {
        "title": "MoE Scholarship",
        "href": "https://www.education.gov.in/scholarships-education-loan",
        "body": "Ministry of Education scholarships and loans.",
    },
    {
        "title": "Post-Matric Scholarship SC/ST/OBC",
        "href": "https://scholarships.gov.in/fresh/searchSchemesInfo",
        "body": "Post-Matric Scholarship for SC, ST, OBC students on NSP.",
    },
]
