from __future__ import annotations

from functools import lru_cache

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class DatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    db_server: str = Field(default="localhost", alias="DB_SERVER")
    db_name: str = Field(default="FitnessCenter", alias="DB_NAME")
    db_driver: str = Field(
        default="ODBC Driver 17 for SQL Server", alias="DB_DRIVER"
    )
    db_trusted_connection: str = Field(default="yes", alias="DB_TRUSTED_CONNECTION")

    @property
    def connection_string(self) -> str:
        return (
            f"DRIVER={{{self.db_driver}}};"
            f"SERVER={self.db_server};"
            f"DATABASE={self.db_name};"
            f"Trusted_Connection={self.db_trusted_connection};"
        )


@lru_cache
def get_database_settings() -> DatabaseSettings:
    return DatabaseSettings()
