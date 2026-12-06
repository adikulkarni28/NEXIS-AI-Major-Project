
from passlib.context import CryptContext


# Configure password hashing
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_password(password):
    """Securely hash a user's password."""
    return pwd_context.hash(password)


def verify_password(plain_password, hashed_password):
    """Verify a password against its stored hash."""
    return pwd_context.verify(
        plain_password,
        hashed_password
    )

from database.user_database import get_user_by_email


def login_user(email, password):
    """Authenticate a user using email and password."""

    user = get_user_by_email(email)

    if user is None:
        return None

    stored_hash = user[3]

    if verify_password(password, stored_hash):
        return {
            "id": user[0],
            "username": user[1],
            "email": user[2]
        }

    return None
