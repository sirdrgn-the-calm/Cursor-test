"""OAuth handlers for Notion, Google, and Airtable."""
import logging
from typing import Optional
from urllib.parse import urlencode
from authlib.integrations.starlette_client import OAuth
from starlette.config import Config as StarletteConfig
from fastapi import HTTPException
import httpx

from config import settings

logger = logging.getLogger(__name__)

# Initialize OAuth
config_data = {
    'NOTION_CLIENT_ID': settings.NOTION_CLIENT_ID,
    'NOTION_CLIENT_SECRET': settings.NOTION_CLIENT_SECRET,
    'GOOGLE_CLIENT_ID': settings.GOOGLE_CLIENT_ID,
    'GOOGLE_CLIENT_SECRET': settings.GOOGLE_CLIENT_SECRET,
    'AIRTABLE_CLIENT_ID': settings.AIRTABLE_CLIENT_ID,
    'AIRTABLE_CLIENT_SECRET': settings.AIRTABLE_CLIENT_SECRET,
}

starlette_config = StarletteConfig(environ=config_data)
oauth = OAuth(starlette_config)


# Notion OAuth Configuration
if settings.NOTION_CLIENT_ID and settings.NOTION_CLIENT_SECRET:
    oauth.register(
        name='notion',
        client_id=settings.NOTION_CLIENT_ID,
        client_secret=settings.NOTION_CLIENT_SECRET,
        authorize_url='https://api.notion.com/v1/oauth/authorize',
        authorize_params={'owner': 'user'},
        access_token_url='https://api.notion.com/v1/oauth/token',
        access_token_params=None,
        client_kwargs={'scope': ''},
    )


# Google OAuth Configuration
if settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET:
    oauth.register(
        name='google',
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET,
        server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
        client_kwargs={
            'scope': 'openid email profile https://www.googleapis.com/auth/spreadsheets https://www.googleapis.com/auth/drive.file'
        },
    )


# Airtable OAuth Configuration
if settings.AIRTABLE_CLIENT_ID and settings.AIRTABLE_CLIENT_SECRET:
    oauth.register(
        name='airtable',
        client_id=settings.AIRTABLE_CLIENT_ID,
        client_secret=settings.AIRTABLE_CLIENT_SECRET,
        authorize_url='https://airtable.com/oauth2/v1/authorize',
        authorize_params=None,
        access_token_url='https://airtable.com/oauth2/v1/token',
        access_token_params=None,
        client_kwargs={
            'scope': 'data.records:read data.records:write schema.bases:read',
            'code_challenge_method': 'S256'
        },
    )


class OAuthHandler:
    """Handle OAuth flows for different services."""
    
    @staticmethod
    async def get_notion_user_info(access_token: str) -> dict:
        """Get Notion user/workspace information."""
        try:
            async with httpx.AsyncClient() as client:
                # Get bot information
                response = await client.get(
                    'https://api.notion.com/v1/users/me',
                    headers={
                        'Authorization': f'Bearer {access_token}',
                        'Notion-Version': '2022-06-28'
                    }
                )
                
                if response.status_code == 200:
                    user_data = response.json()
                    return {
                        'workspace_name': user_data.get('name', 'Notion Workspace'),
                        'user_id': user_data.get('id'),
                        'type': user_data.get('type')
                    }
        except Exception as e:
            logger.error(f"Error getting Notion user info: {e}")
        
        return {'workspace_name': 'Notion Workspace'}
    
    @staticmethod
    async def get_google_user_info(access_token: str) -> dict:
        """Get Google user information."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    'https://www.googleapis.com/oauth2/v2/userinfo',
                    headers={'Authorization': f'Bearer {access_token}'}
                )
                
                if response.status_code == 200:
                    user_data = response.json()
                    return {
                        'email': user_data.get('email'),
                        'name': user_data.get('name'),
                        'picture': user_data.get('picture')
                    }
        except Exception as e:
            logger.error(f"Error getting Google user info: {e}")
        
        return {}
    
    @staticmethod
    async def get_airtable_user_info(access_token: str) -> dict:
        """Get Airtable user information."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    'https://api.airtable.com/v0/meta/whoami',
                    headers={'Authorization': f'Bearer {access_token}'}
                )
                
                if response.status_code == 200:
                    user_data = response.json()
                    return {
                        'email': user_data.get('email'),
                        'id': user_data.get('id'),
                        'scopes': user_data.get('scopes')
                    }
        except Exception as e:
            logger.error(f"Error getting Airtable user info: {e}")
        
        return {}
    
    @staticmethod
    async def refresh_google_token(refresh_token: str) -> Optional[dict]:
        """Refresh Google OAuth token."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    'https://oauth2.googleapis.com/token',
                    data={
                        'client_id': settings.GOOGLE_CLIENT_ID,
                        'client_secret': settings.GOOGLE_CLIENT_SECRET,
                        'refresh_token': refresh_token,
                        'grant_type': 'refresh_token'
                    }
                )
                
                if response.status_code == 200:
                    return response.json()
        except Exception as e:
            logger.error(f"Error refreshing Google token: {e}")
        
        return None
    
    @staticmethod
    def is_oauth_configured(service: str) -> bool:
        """Check if OAuth is configured for a service."""
        if service == 'notion':
            return bool(settings.NOTION_CLIENT_ID and settings.NOTION_CLIENT_SECRET)
        elif service == 'google':
            return bool(settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET)
        elif service == 'airtable':
            return bool(settings.AIRTABLE_CLIENT_ID and settings.AIRTABLE_CLIENT_SECRET)
        return False

