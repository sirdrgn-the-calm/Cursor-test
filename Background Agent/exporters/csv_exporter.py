"""CSV export functionality."""
import logging
from typing import List, Optional
from pathlib import Path
import pandas as pd
from datetime import datetime

from config import settings

logger = logging.getLogger(__name__)


class CSVExporter:
    """Export products to CSV format."""
    
    def export(self, products: List[dict], filename: Optional[str] = None) -> Path:
        """
        Export products to CSV file.
        
        Args:
            products: List of product dictionaries
            filename: Optional filename (will be generated if not provided)
            
        Returns:
            Path to the exported file
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"products_export_{timestamp}.csv"
        
        filepath = settings.EXPORT_DIR / filename
        
        # Flatten products for DataFrame
        flattened_products = self._flatten_products(products)
        
        # Create DataFrame
        df = pd.DataFrame(flattened_products)
        
        # Export to CSV
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        
        logger.info(f"Exported {len(products)} products to {filepath}")
        return filepath
    
    def _flatten_products(self, products: List[dict]) -> List[dict]:
        """Flatten product dictionaries for export."""
        flattened = []
        
        for product in products:
            flat = {
                'name': product.get('name'),
                'url': product.get('url'),
                'sku': product.get('sku'),
                'brand': product.get('brand'),
                'price': product.get('price'),
                'currency': product.get('currency'),
                'sale_price': product.get('sale_price'),
                'discount_percentage': product.get('discount_percentage'),
                'description': product.get('description'),
                'in_stock': product.get('in_stock'),
                'stock_quantity': product.get('stock_quantity'),
                'category': product.get('category'),
                'rating': product.get('rating'),
                'review_count': product.get('review_count'),
                'source_domain': product.get('source_domain'),
            }
            
            # Add specifications as JSON string
            specs = product.get('specifications')
            if specs:
                import json
                flat['specifications'] = json.dumps(specs)
            
            # Add features as comma-separated list
            features = product.get('features') or []
            flat['features'] = ', '.join(features) if features else None
            
            # Add images as comma-separated list
            images = product.get('images') or []
            flat['images'] = ', '.join(images) if images else None
            
            flattened.append(flat)
        
        return flattened

