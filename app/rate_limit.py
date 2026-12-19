"""Database-backed rate limiting shared by all Gunicorn workers."""

import hashlib
from datetime import datetime, timedelta, timezone

from sqlalchemy import case, or_
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from .models import RateLimitBucket, db


def consume_rate_limit(scope, identity, limit, window_seconds):
    """Atomically consume one slot; return False when the bucket is exhausted."""
    raw_key = f"{scope}:{identity}"
    key = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(seconds=window_seconds)
    table = RateLimitBucket.__table__
    dialect = db.engine.dialect.name

    if dialect == "postgresql":
        statement = pg_insert(table)
    elif dialect == "sqlite":
        statement = sqlite_insert(table)
    else:
        raise RuntimeError("Rate limiting requires PostgreSQL or SQLite.")

    statement = statement.values(
        bucket_key=key, window_started_at=now, request_count=1
    )
    expired = table.c.window_started_at <= cutoff
    statement = statement.on_conflict_do_update(
        index_elements=[table.c.bucket_key],
        set_={
            "window_started_at": case(
                (expired, now), else_=table.c.window_started_at
            ),
            "request_count": case(
                (expired, 1), else_=table.c.request_count + 1
            ),
        },
        where=or_(expired, table.c.request_count < limit),
    ).returning(table.c.request_count)

    result = db.session.execute(statement).scalar_one_or_none()
    db.session.commit()
    return result is not None
