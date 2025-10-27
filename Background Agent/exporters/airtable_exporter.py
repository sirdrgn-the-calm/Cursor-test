"""Airtable export functionality."""
import logging
from typing import List, Optional
from pyairtable import Api

from config import settings

logger = logging.getLogger(__name__)


class AirtableExporter:
    """Export products to Airtable."""
    
    def __init__(self, api_key: Optional[str] = None):
        key = api_key or settings.AIRTABLE_API_KEY
        if not key:
            raise ValueError("AIRTABLE_API_KEY not configured")
        
        self.api = Api(key)
    
    def export(self, products: List[dict], base_id: str, table_name: str = "Products") -> dict:
        """
        Export products to Airtable.
        
        Args:
            products: List of product dictionaries
            base_id: Airtable base ID
            table_name: Table name
            
        Returns:
            Export results
        """
        table = self.api.table(base_id, table_name)
        
        success_count = 0
        failed_count = 0
        errors = []
        
        # Batch create records (Airtable allows 10 at a time)
        batch_size = 10
        for i in range(0, len(products), batch_size):
            batch = products[i:i+batch_size]
            
            try:
                records = [self._product_to_fields(p) for p in batch]
                table.batch_create(records)
                success_count += len(batch)
            except Exception as e:
                logger.error(f"Failed to export batch to Airtable: {e}")
                failed_count += len(batch)
                errors.append(str(e))
        
        logger.info(f"Exported {success_count}/{len(products)} products to Airtable")
        
        return {
            'success': success_count,
            'failed': failed_count,
            'errors': errors
        }
    
    def _product_to_fields(self, product: dict) -> dict:
        """Convert product to Airtable fields."""
        fields = {}
        
        if product.get('name'):
            fields['Name'] = str(product['name'])
        
        if product.get('url'):
            fields['URL'] = str(product['url'])
        
        if product.get('sku'):
            fields['SKU'] = str(product['sku'])
        
        if product.get('brand'):
            fields['Brand'] = str(product['brand'])
        
        if product.get('price') is not None:
            fields['Price'] = float(product['price'])
        
        if product.get('sale_price') is not None:
            fields['Sale Price'] = float(product['sale_price'])
        
        if product.get('currency'):
            fields['Currency'] = str(product['currency'])
        
        if product.get('description'):
            # Airtable has a 100k character limit per field
            fields['Description'] = str(product['description'])[:100000]
        
        if product.get('in_stock'):
            fields['In Stock'] = str(product['in_stock'])
        
        if product.get('rating') is not None:
            fields['Rating'] = float(product['rating'])
        
        if product.get('review_count') is not None:
            fields['Review Count'] = int(product['review_count'])
        
        if product.get('category'):
            fields['Category'] = str(product['category'])
        
        if product.get('source_domain'):
            fields['Source'] = str(product['source_domain'])
        
        # Convert lists to strings
        if product.get('images'):
            fields['Images'] = ', '.join(product['images'][:5])
        
        if product.get('features'):
            fields['Features'] = '\n'.join(product['features'][:20])
        
        return fields

