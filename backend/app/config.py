import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Security Settings
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "super-secret-jwt-key-change-in-production-2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

# Storage Settings
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
USER_DATA_FILE = DATA_DIR / "user.json"

# CORS Settings
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
]
