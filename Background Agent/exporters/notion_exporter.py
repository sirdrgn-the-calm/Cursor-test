"""Notion export functionality."""
import logging
from typing import List, Optional
from notion_client import Client

from config import settings

logger = logging.getLogger(__name__)


class NotionExporter:
    """Export products to Notion database."""
    
    def __init__(self, api_token: Optional[str] = None):
        token = api_token or settings.NOTION_TOKEN
        if not token:
            raise ValueError("NOTION_TOKEN not configured")
        
        self.client = Client(auth=token)
    
    def export(self, products: List[dict], database_id: str) -> dict:
        """
        Export products to Notion database.
        
        Args:
            products: List of product dictionaries
            database_id: Notion database ID
            
        Returns:
            Export results
        """
        success_count = 0
        failed_count = 0
        errors = []
        
        for product in products:
            try:
                self._create_page(database_id, product)
                success_count += 1
            except Exception as e:
                logger.error(f"Failed to export product to Notion: {e}")
                failed_count += 1
                errors.append(str(e))
        
        logger.info(f"Exported {success_count}/{len(products)} products to Notion")
        
        return {
            'success': success_count,
            'failed': failed_count,
            'errors': errors[:10]  # First 10 errors
        }
    
    def _create_page(self, database_id: str, product: dict):
        """Create a Notion page for a product."""
        properties = {
            'Name': {
                'title': [
                    {
                        'text': {
                            'content': product.get('name', 'Unnamed Product')[:2000]
                        }
                    }
                ]
            }
        }
        
        # Add other properties if they exist in the database
        if product.get('url'):
            properties['URL'] = {
                'url': product.get('url')
            }
        
        if product.get('price') is not None:
            properties['Price'] = {
                'number': product.get('price')
            }
        
        if product.get('brand'):
            properties['Brand'] = {
                'rich_text': [
                    {
                        'text': {
                            'content': str(product.get('brand'))[:2000]
                        }
                    }
                ]
            }
        
        if product.get('description'):
            properties['Description'] = {
                'rich_text': [
                    {
                        'text': {
                            'content': str(product.get('description'))[:2000]
                        }
                    }
                ]
            }
        
        if product.get('in_stock'):
            properties['In Stock'] = {
                'select': {
                    'name': str(product.get('in_stock'))
                }
            }
        
        if product.get('rating') is not None:
            properties['Rating'] = {
                'number': product.get('rating')
            }
        
        # Create the page
        self.client.pages.create(
            parent={'database_id': database_id},
            properties=properties
        )
    
    def create_database(self, page_id: str, title: str = "Products") -> str:
        """
        Create a new Notion database for products.
        
        Args:
            page_id: Parent page ID
            title: Database title
            
        Returns:
            Database ID
        """
        database = self.client.databases.create(
            parent={'page_id': page_id},
            title=[
                {
                    'text': {
                        'content': title
                    }
                }
            ],
            properties={
                'Name': {
                    'title': {}
                },
                'URL': {
                    'url': {}
                },
                'Price': {
                    'number': {
                        'format': 'dollar'
                    }
                },
                'Brand': {
                    'rich_text': {}
                },
                'Description': {
                    'rich_text': {}
                },
                'In Stock': {
                    'select': {
                        'options': [
                            {'name': 'In Stock', 'color': 'green'},
                            {'name': 'Out of Stock', 'color': 'red'},
                            {'name': 'Pre-Order', 'color': 'yellow'}
                        ]
                    }
                },
                'Rating': {
                    'number': {}
                },
                'Source': {
                    'rich_text': {}
                }
            }
        )
        
        return database['id']

