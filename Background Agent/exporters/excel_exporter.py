"""Excel export functionality."""
import logging
from typing import List, Optional
from pathlib import Path
import pandas as pd
from datetime import datetime

from config import settings

logger = logging.getLogger(__name__)


class ExcelExporter:
    """Export products to Excel format."""
    
    def export(self, products: List[dict], filename: Optional[str] = None) -> Path:
        """
        Export products to Excel file.
        
        Args:
            products: List of product dictionaries
            filename: Optional filename (will be generated if not provided)
            
        Returns:
            Path to the exported file
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"products_export_{timestamp}.xlsx"
        
        filepath = settings.EXPORT_DIR / filename
        
        # Flatten products for DataFrame
        flattened_products = self._flatten_products(products)
        
        # Create DataFrame
        df = pd.DataFrame(flattened_products)
        
        # Export to Excel with formatting
        with pd.ExcelWriter(filepath, engine='xlsxwriter') as writer:
            df.to_excel(writer, sheet_name='Products', index=False)
            
            # Get workbook and worksheet
            workbook = writer.book
            worksheet = writer.sheets['Products']
            
            # Add formatting
            header_format = workbook.add_format({
                'bold': True,
                'bg_color': '#4472C4',
                'font_color': 'white',
                'border': 1
            })
            
            # Format header row
            for col_num, value in enumerate(df.columns.values):
                worksheet.write(0, col_num, value, header_format)
                # Auto-adjust column width
                column_len = max(df[value].astype(str).str.len().max(), len(value)) + 2
                worksheet.set_column(col_num, col_num, min(column_len, 50))
        
        logger.info(f"Exported {len(products)} products to {filepath}")
        return filepath
    
    def _flatten_products(self, products: List[dict]) -> List[dict]:
        """Flatten product dictionaries for export."""
        flattened = []
        
        for product in products:
            flat = {
                'Name': product.get('name'),
                'URL': product.get('url'),
                'SKU': product.get('sku'),
                'Brand': product.get('brand'),
                'Price': product.get('price'),
                'Currency': product.get('currency'),
                'Sale Price': product.get('sale_price'),
                'Discount %': product.get('discount_percentage'),
                'Description': product.get('description'),
                'In Stock': product.get('in_stock'),
                'Stock Quantity': product.get('stock_quantity'),
                'Category': product.get('category'),
                'Rating': product.get('rating'),
                'Review Count': product.get('review_count'),
                'Source Domain': product.get('source_domain'),
            }
            
            # Add specifications as separate columns
            specs = product.get('specifications') or {}
            for key, value in specs.items():
                flat[f'Spec: {key}'] = value
            
            # Add features as comma-separated list
            features = product.get('features') or []
            flat['Features'] = ', '.join(features) if features else None
            
            # Add images as comma-separated list
            images = product.get('images') or []
            flat['Images'] = ', '.join(images[:3]) if images else None  # First 3 images
            
            flattened.append(flat)
        
        return flattened

