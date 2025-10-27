"""Google Sheets export functionality."""
import logging
import json
import tempfile
from typing import List, Optional, Union, Dict
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

from config import settings

logger = logging.getLogger(__name__)


class SheetsExporter:
    """Export products to Google Sheets."""
    
    def __init__(self, credentials_json: Optional[Union[str, Dict]] = None):
        scope = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive.file'
        ]
        
        # Handle OAuth credentials (dict with type='oauth')
        if isinstance(credentials_json, dict) and credentials_json.get('type') == 'oauth':
            # OAuth flow
            creds = Credentials(
                token=credentials_json['access_token'],
                refresh_token=credentials_json.get('refresh_token'),
                token_uri='https://oauth2.googleapis.com/token',
                client_id=settings.GOOGLE_CLIENT_ID,
                client_secret=settings.GOOGLE_CLIENT_SECRET,
                scopes=scope
            )
            self.client = gspread.authorize(creds)
        
        elif isinstance(credentials_json, str):
            # Service account JSON string
            creds_dict = json.loads(credentials_json)
            creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
            self.client = gspread.authorize(creds)
        
        elif settings.GOOGLE_CREDENTIALS_PATH:
            # Service account file path from settings
            creds = ServiceAccountCredentials.from_json_keyfile_name(
                settings.GOOGLE_CREDENTIALS_PATH,
                scope
            )
            self.client = gspread.authorize(creds)
        
        else:
            raise ValueError("Google credentials not configured")

    
    def export(self, products: List[dict], spreadsheet_name: Optional[str] = None,
               spreadsheet_id: Optional[str] = None) -> dict:
        """
        Export products to Google Sheets.
        
        Args:
            products: List of product dictionaries
            spreadsheet_name: Name for new spreadsheet (if creating)
            spreadsheet_id: ID of existing spreadsheet (if updating)
            
        Returns:
            Export results with spreadsheet URL
        """
        # Get or create spreadsheet
        if spreadsheet_id:
            sheet = self.client.open_by_key(spreadsheet_id)
        elif spreadsheet_name:
            sheet = self.client.create(spreadsheet_name)
        else:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            sheet = self.client.create(f"Products Export {timestamp}")
        
        # Get first worksheet
        worksheet = sheet.get_worksheet(0)
        
        # Clear existing data
        worksheet.clear()
        
        # Prepare data
        rows = self._prepare_rows(products)
        
        # Update worksheet
        worksheet.update('A1', rows)
        
        # Format header row
        worksheet.format('A1:Z1', {
            'textFormat': {'bold': True},
            'backgroundColor': {'red': 0.27, 'green': 0.45, 'blue': 0.77}
        })
        
        logger.info(f"Exported {len(products)} products to Google Sheets")
        
        return {
            'success': len(products),
            'url': sheet.url,
            'spreadsheet_id': sheet.id
        }
    
    def _prepare_rows(self, products: List[dict]) -> List[List]:
        """Prepare rows for Google Sheets."""
        # Header row
        headers = [
            'Name', 'URL', 'SKU', 'Brand', 'Price', 'Currency',
            'Sale Price', 'Discount %', 'Description', 'In Stock',
            'Stock Quantity', 'Category', 'Rating', 'Review Count',
            'Features', 'Images', 'Source'
        ]
        
        rows = [headers]
        
        # Data rows
        for product in products:
            row = [
                product.get('name', ''),
                product.get('url', ''),
                product.get('sku', ''),
                product.get('brand', ''),
                product.get('price', ''),
                product.get('currency', ''),
                product.get('sale_price', ''),
                product.get('discount_percentage', ''),
                product.get('description', ''),
                product.get('in_stock', ''),
                product.get('stock_quantity', ''),
                product.get('category', ''),
                product.get('rating', ''),
                product.get('review_count', ''),
                ', '.join(product.get('features', [])[:10]),
                ', '.join(product.get('images', [])[:3]),
                product.get('source_domain', '')
            ]
            rows.append(row)
        
        return rows

