"""Session token helpers."""

from datetime import datetime, timedelta

SESSION_HOURS = 8


def new_session_expiry() -> datetime:
    """Expiry time for a new session, stored in UTC."""
    return datetime.utcnow() + timedelta(hours=SESSION_HOURS)


def is_session_valid(expires_at: datetime) -> bool:
    """True if the session has not expired yet."""
    return datetime.now() < expires_at
