"""Base settings class for all mees.st apps.

Subclass this in each app's config/settings.py and add app-specific fields.
The subclass MUST set model_config with its own env_file path.
"""

from pydantic_settings import BaseSettings


class BaseAppSettings(BaseSettings):
    # Postgres
    db_host: str = "postgres"
    db_port: int = 5432
    db_name: str = ""
    db_user: str = ""
    db_password: str = ""
    db_sslmode: str = "prefer"

    # Auth
    auth_enabled: bool = True
    dev_user_email: str = "stu@mees.st"
    cors_origins: list[str] = ["http://localhost:5173"]

    # API server
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Connection pool
    db_pool_min: int = 2
    db_pool_max: int = 10

    # Usage tracking
    usage_dsn: str = ""
    dash_registry_key: str = ""

    @property
    def dsn(self) -> str:
        return (
            f"host={self.db_host} port={self.db_port} dbname={self.db_name} "
            f"user={self.db_user} password={self.db_password} sslmode={self.db_sslmode}"
        )

    def cross_dsn(self, db_name: str, db_user: str, db_password: str) -> str:
        """DSN for connecting to a different database on the same host."""
        return (
            f"host={self.db_host} port={self.db_port} dbname={db_name} "
            f"user={db_user} password={db_password} sslmode={self.db_sslmode}"
        )
