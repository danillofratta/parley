import sys
from uuid import UUID

if sys.version_info >= (3, 14):
    from uuid import uuid7
else:  # pragma: no cover - Python 3.13 needs the uuid6 backport
    from uuid6 import uuid7


def new_id() -> UUID:
    """Return a new time-ordered identity (UUID v7) for entities and events."""
    return uuid7()
