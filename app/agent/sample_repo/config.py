"""Runtime configuration read from environment variables."""

import os


def get_int(name: str, default: int) -> int:
    return int(os.environ.get(name, default))


def get_flag(name: str, default: str = "false") -> bool:
    """Read a boolean feature flag, e.g. ENABLE_BETA_SEARCH=true."""
    return bool(os.environ.get(name, default))


ENABLE_BETA_SEARCH = get_flag("ENABLE_BETA_SEARCH")
MAX_UPLOAD_MB = get_int("MAX_UPLOAD_MB", 25)
