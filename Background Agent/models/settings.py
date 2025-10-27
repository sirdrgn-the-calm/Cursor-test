"""Settings model for storing user API keys and configuration."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text
from cryptography.fernet import Fernet
import base64
import os

from database import Base


class Settings(Base):
    """Settings model for API keys and configuration."""
    
    __tablename__ = "settings"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Manual API Keys (encrypted) - Fallback method
    notion_token = Column(Text)
    airtable_api_key = Column(Text)
    google_credentials = Column(Text)
    
    # OAuth Tokens (encrypted) - Primary method
    notion_oauth_token = Column(Text)
    notion_refresh_token = Column(Text)
    notion_workspace_name = Column(String(200))
    
    airtable_oauth_token = Column(Text)
    airtable_refresh_token = Column(Text)
    airtable_user_email = Column(String(200))
    
    google_oauth_token = Column(Text)
    google_refresh_token = Column(Text)
    google_user_email = Column(String(200))
    
    # User identification (for multi-user support in future)
    user_id = Column(String(100), default="default", index=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @staticmethod
    def get_encryption_key():
        """Get or create encryption key."""
        key_file = "encryption.key"
        if os.path.exists(key_file):
            with open(key_file, "rb") as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(key_file, "wb") as f:
                f.write(key)
            return key
    
    def encrypt_value(self, value: str) -> str:
        """Encrypt a value."""
        if not value:
            return ""
        key = self.get_encryption_key()
        f = Fernet(key)
        return f.encrypt(value.encode()).decode()
    
    def decrypt_value(self, encrypted_value: str) -> str:
        """Decrypt a value."""
        if not encrypted_value:
            return ""
        try:
            key = self.get_encryption_key()
            f = Fernet(key)
            return f.decrypt(encrypted_value.encode()).decode()
        except Exception:
            return ""
    
    def to_dict(self, include_keys: bool = False):
        """Convert settings to dictionary."""
        data = {
            "id": self.id,
            "user_id": self.user_id,
            # Manual API key status
            "has_notion_token": bool(self.notion_token),
            "has_airtable_key": bool(self.airtable_api_key),
            "has_google_credentials": bool(self.google_credentials),
            # OAuth status
            "notion_oauth_connected": bool(self.notion_oauth_token),
            "notion_workspace_name": self.notion_workspace_name,
            "airtable_oauth_connected": bool(self.airtable_oauth_token),
            "airtable_user_email": self.airtable_user_email,
            "google_oauth_connected": bool(self.google_oauth_token),
            "google_user_email": self.google_user_email,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        
        if include_keys:
            data.update({
                "notion_token": self.decrypt_value(self.notion_token) if self.notion_token else "",
                "airtable_api_key": self.decrypt_value(self.airtable_api_key) if self.airtable_api_key else "",
                "google_credentials": self.decrypt_value(self.google_credentials) if self.google_credentials else "",
            })
        
        return data

