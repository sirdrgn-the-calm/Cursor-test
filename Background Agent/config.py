"""Application configuration."""
import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # Database
    DATABASE_URL: str = "sqlite:///./products.db"
    
    # API Keys (optional - fallback for manual entry)
    NOTION_TOKEN: str = ""
    AIRTABLE_API_KEY: str = ""
    GOOGLE_CREDENTIALS_PATH: str = ""
    
    # OAuth Settings
    # Application URL (used for OAuth callbacks)
    APP_URL: str = "http://localhost:8000"
    
    # Notion OAuth
    NOTION_CLIENT_ID: str = ""
    NOTION_CLIENT_SECRET: str = ""
    NOTION_REDIRECT_URI: str = ""
    
    # Google OAuth
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = ""
    
    # Airtable OAuth
    AIRTABLE_CLIENT_ID: str = ""
    AIRTABLE_CLIENT_SECRET: str = ""
    AIRTABLE_REDIRECT_URI: str = ""
    
    # Scraping Settings
    MAX_CONCURRENT_REQUESTS: int = 5
    REQUEST_TIMEOUT: int = 30
    USER_AGENT: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    RESPECT_ROBOTS_TXT: bool = True
    
    # Storage
    EXPORT_DIR: Path = Path("./exports")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

# Create export directory if it doesn't exist
settings.EXPORT_DIR.mkdir(exist_ok=True)

