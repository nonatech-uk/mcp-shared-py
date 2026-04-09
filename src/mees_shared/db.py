"""psycopg2 ThreadedConnectionPool helpers."""

from collections.abc import Generator

from psycopg2.pool import ThreadedConnectionPool

pool: ThreadedConnectionPool | None = None


def init_pool(dsn: str, min_conn: int = 2, max_conn: int = 10) -> None:
    """Create the connection pool. Called once at app startup."""
    global pool
    pool = ThreadedConnectionPool(min_conn, max_conn, dsn)


def close_pool() -> None:
    """Close all connections. Called at app shutdown."""
    global pool
    if pool:
        pool.closeall()
        pool = None


def get_conn() -> Generator:
    """FastAPI dependency — yields a psycopg2 connection, returns it to pool after."""
    assert pool is not None, "Connection pool not initialised"
    conn = pool.getconn()
    try:
        yield conn
    finally:
        pool.putconn(conn)
