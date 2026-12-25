from datetime import datetime, UTC

def get_utc_now() -> datetime:
    """
    Returns the current UTC datetime.
    """
    return datetime.now(UTC)