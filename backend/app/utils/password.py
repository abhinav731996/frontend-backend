# pyrefly: ignore [missing-import]
import bcrypt
from app.utils.logger import logger

# Ensure compatibility with passlib/bcrypt version check if passlib is used,
# or provide clean direct bcrypt implementation.
if hasattr(bcrypt, "__version__") and not hasattr(bcrypt, "__about__"):
    try:
        bcrypt.__about__ = type("about", (), {"__version__": bcrypt.__version__})()
    except Exception:
        pass

def hash_password(password: str) -> str:
    """Hash a raw plaintext password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a raw plaintext password against a stored hashed password."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception as e:
        logger.warning(f"Password verification error: {str(e)}")
        return False