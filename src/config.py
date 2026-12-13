"""Application configuration loaded from environment variables or .env."""

from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Security
    token_encryption_key: str = Field(default="", description="Fernet key for encrypting OAuth tokens")

    # Database
    database_url: str = Field(default="", description="Neon PostgreSQL connection string")

    # LLMs
    gemini_api_key: str = Field(default="", description="Google AI Studio Gemini API key")
    groq_api_key: str = Field(default="", description="Groq API key")

    # Research
    tavily_api_key: str = Field(default="", description="Tavily Search API key")
    unsplash_access_key: str = Field(default="", description="Optional Pexels API key for real post images")

    # LinkedIn & Mobile OAuth
    linkedin_client_id: str = Field(default="")
    linkedin_client_secret: str = Field(default="")
    linkedin_redirect_uri: str = Field(default="")
    oauth_login_secret: str = Field(default="", description="Shared secret protecting mobile OAuth login")
    oauth_base_url: str = Field(default="", description="Public Render URL, e.g. https://linkedai-oauth.onrender.com")

    # Buffer (Separate LinkedIn Page Publishing)
    buffer_api_key: str = Field(default="")
    buffer_channel_id: str = Field(default="")
    linkedin_profile_url: str = Field(default="", description="Personal profile URL appended to Page posts")

    # Cloudflare Workers AI (Free FLUX.1-schnell Image Generation)
    cloudflare_account_id: str = Field(default="")
    cloudflare_api_token: str = Field(default="")

    # Telegram
    telegram_bot_token: str = Field(default="")
    telegram_chat_id: str = Field(default="")

    # App
    environment: str = Field(default="development")
    log_level: str = Field(default="INFO")

    def secret_values(self) -> list[str]:
        """Return non-empty secret strings for log redaction."""
        candidates = [
            self.token_encryption_key,
            self.database_url,
            self.gemini_api_key,
            self.groq_api_key,
            self.tavily_api_key,
            self.linkedin_client_secret,
            self.oauth_login_secret,
            self.buffer_api_key,
            self.cloudflare_api_token,
            self.telegram_bot_token,
        ]
        return [value for value in candidates if value and len(value) >= 6]


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()