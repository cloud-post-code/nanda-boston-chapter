"""Runtime configuration, read from the environment."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file="../.env", extra="ignore")

    database_url: str = "sqlite:///./local.db"
    auto_create_schema: bool = False
    app_url: str = "http://localhost:8000"
    chapter_node_url: str = ""
    chapter_id: str = "boston"
    chapter_name: str = "Project NANDA Boston"
    admin_emails: str = ""
    session_ttl_days: int = 30
    rate_auth_per_min: int = 30
    frontend_dist: str = ""
    site_dir: str = ""
    join_origins: str = ""
    muse_url: str = ""
    instinct_url: str = ""
    nanda_index_skill_url: str = "https://my.nandaindex.org/SKILL.md"
    nanda_index_api_url: str = "https://api.nandaindex.org"

    # Town Square LLM configuration
    town_llm_provider: str = "mock"
    town_llm_api_key: str = ""
    town_llm_model: str = ""
    town_llm_base_url: str = ""

    @property
    def sqlalchemy_url(self) -> str:
        url = self.database_url
        for prefix in ("postgres://", "postgresql://"):
            if url.startswith(prefix):
                return "postgresql+psycopg://" + url[len(prefix) :]
        return url

    @property
    def base_url(self) -> str:
        return self.app_url.rstrip("/")

    @property
    def cookie_secure(self) -> bool:
        return self.app_url.startswith("https://")

    @property
    def join_origin_list(self) -> list[str]:
        """Other sites whose pages may post the join form here."""
        return [o.strip().rstrip("/") for o in self.join_origins.split(",") if o.strip()]

    @property
    def admin_email_set(self) -> set[str]:
        return {e.strip().lower() for e in self.admin_emails.split(",") if e.strip()}


@lru_cache
def get_settings() -> Settings:
    return Settings()
