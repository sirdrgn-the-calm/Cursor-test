"""Intelligent scraper with multiple extraction strategies."""
import logging
import json
import re
from typing import Dict, Any, List, Optional
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
import time

from config import settings
from utils.helpers import (
    clean_text,
    parse_price,
    extract_structured_data,
    extract_currency,
    extract_domain
)

logger = logging.getLogger(__name__)


class IntelligentScraper:
    """Intelligent web scraper with multiple extraction strategies."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': settings.USER_AGENT
        })
    
    def scrape_product(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Scrape product information from a URL.
        
        Uses multiple strategies in order:
        1. JSON-LD structured data
        2. Open Graph / Meta tags
        3. Common HTML patterns
        4. Trafilatura content extraction
        
        Args:
            url: Product page URL
            
        Returns:
            Dictionary with product information or None
        """
        try:
            response = self.session.get(url, timeout=settings.REQUEST_TIMEOUT)
            response.raise_for_status()
            html = response.text
            
            # Try multiple extraction strategies
            product = self._extract_from_structured_data(html, url)
            
            if not product or not product.get('name'):
                product = self._extract_from_html(html, url)
            
            # Enrich with additional data
            if product:
                product['url'] = url
                product['source_domain'] = extract_domain(url)
            
            return product
        
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None
    
    def _extract_from_structured_data(self, html: str, url: str) -> Dict[str, Any]:
        """Extract product data from JSON-LD structured data."""
        product = {}
        
        try:
            structured = extract_structured_data(html)
            json_ld_list = structured.get('json_ld', [])
            
            # Find Product schema
            product_schema = None
            for item in json_ld_list:
                if isinstance(item, dict):
                    item_type = item.get('@type', '')
                    if item_type == 'Product' or (isinstance(item_type, list) and 'Product' in item_type):
                        product_schema = item
                        break
            
            if product_schema:
                logger.info(f"Found Product schema at {url}")
                
                # Basic info
                product['name'] = product_schema.get('name')
                product['description'] = product_schema.get('description')
                product['sku'] = product_schema.get('sku')
                product['brand'] = self._extract_brand(product_schema.get('brand'))
                
                # Images
                images = product_schema.get('image', [])
                if isinstance(images, str):
                    images = [images]
                elif isinstance(images, dict):
                    images = [images.get('url', '')]
                product['images'] = [urljoin(url, img) for img in images if img]
                
                # Price
                offers = product_schema.get('offers', {})
                if isinstance(offers, list):
                    offers = offers[0] if offers else {}
                
                if offers:
                    product['price'] = self._parse_offer_price(offers.get('price'))
                    product['currency'] = offers.get('priceCurrency', 'USD')
                    product['in_stock'] = self._parse_availability(offers.get('availability'))
                
                # Ratings
                rating = product_schema.get('aggregateRating', {})
                if rating:
                    product['rating'] = rating.get('ratingValue')
                    product['review_count'] = rating.get('reviewCount')
                
                # Additional properties
                product['additional_data'] = {
                    'mpn': product_schema.get('mpn'),
                    'gtin': product_schema.get('gtin'),
                    'category': product_schema.get('category'),
                }
        
        except Exception as e:
            logger.error(f"Error extracting structured data: {e}")
        
        return product
    
    def _extract_from_html(self, html: str, url: str) -> Dict[str, Any]:
        """Extract product data from HTML using common patterns."""
        product = {}
        soup = BeautifulSoup(html, 'lxml')
        
        # Product name
        product['name'] = self._extract_product_name(soup)
        
        # Price
        price_info = self._extract_price(soup)
        product.update(price_info)
        
        # Description
        product['description'] = self._extract_description(soup)
        
        # Images
        product['images'] = self._extract_images(soup, url)
        
        # Brand
        product['brand'] = self._extract_brand_from_html(soup)
        
        # SKU
        product['sku'] = self._extract_sku(soup)
        
        # Specifications
        product['specifications'] = self._extract_specifications(soup)
        
        # Features
        product['features'] = self._extract_features(soup)
        
        # Stock
        product['in_stock'] = self._extract_stock_status(soup)
        
        # Categories
        product['categories'] = self._extract_categories(soup)
        
        return product
    
    def _extract_product_name(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract product name from HTML."""
        # Try common selectors
        selectors = [
            {'name': 'h1', 'class_': re.compile(r'product.*title|title.*product', re.I)},
            {'name': 'h1', 'class_': re.compile(r'product.*name|name.*product', re.I)},
            {'name': 'h1'},
            {'name': 'div', 'class_': re.compile(r'product.*title', re.I)},
            {'itemprop': 'name'},
        ]
        
        for selector in selectors:
            element = soup.find(**selector)
            if element:
                name = clean_text(element.get_text())
                if name:
                    return name
        
        return None
    
    def _extract_price(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract price information from HTML."""
        import re
        
        price_info = {}
        
        # Try common price selectors
        price_selectors = [
            {'class_': re.compile(r'price(?!.*was).*current|current.*price', re.I)},
            {'class_': re.compile(r'product.*price(?!.*was)', re.I)},
            {'itemprop': 'price'},
            {'class_': re.compile(r'price', re.I)},
        ]
        
        sale_selectors = [
            {'class_': re.compile(r'sale.*price|price.*sale', re.I)},
            {'class_': re.compile(r'special.*price|price.*special', re.I)},
            {'class_': re.compile(r'offer.*price|price.*offer', re.I)},
        ]
        
        # Extract regular price
        for selector in price_selectors:
            element = soup.find(**selector)
            if element:
                price_text = clean_text(element.get_text())
                price = parse_price(price_text)
                if price:
                    price_info['price'] = price
                    price_info['currency'] = extract_currency(price_text)
                    break
        
        # Extract sale price
        for selector in sale_selectors:
            element = soup.find(**selector)
            if element:
                price_text = clean_text(element.get_text())
                sale_price = parse_price(price_text)
                if sale_price:
                    price_info['sale_price'] = sale_price
                    # Calculate discount if we have regular price
                    if price_info.get('price') and price_info['price'] > sale_price:
                        discount = ((price_info['price'] - sale_price) / price_info['price']) * 100
                        price_info['discount_percentage'] = round(discount, 2)
                    break
        
        return price_info
    
    def _extract_description(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract product description."""
        import re
        
        selectors = [
            {'class_': re.compile(r'product.*description|description.*product', re.I)},
            {'id': re.compile(r'product.*description|description.*product', re.I)},
            {'itemprop': 'description'},
        ]
        
        for selector in selectors:
            element = soup.find(**selector)
            if element:
                # Remove script and style tags
                for tag in element.find_all(['script', 'style']):
                    tag.decompose()
                
                description = clean_text(element.get_text())
                if description and len(description) > 20:
                    return description
        
        return None
    
    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract product images."""
        import re
        
        images = []
        
        # Try common image selectors
        selectors = [
            {'class_': re.compile(r'product.*image|image.*product', re.I)},
            {'id': re.compile(r'product.*image|image.*product', re.I)},
            {'itemprop': 'image'},
        ]
        
        for selector in selectors:
            elements = soup.find_all('img', **selector)
            for img in elements:
                src = img.get('src') or img.get('data-src') or img.get('data-lazy-src')
                if src:
                    full_url = urljoin(base_url, src)
                    if full_url not in images:
                        images.append(full_url)
        
        return images[:10]  # Limit to 10 images
    
    def _extract_brand_from_html(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract brand from HTML."""
        import re
        
        selectors = [
            {'class_': re.compile(r'brand', re.I)},
            {'itemprop': 'brand'},
        ]
        
        for selector in selectors:
            element = soup.find(**selector)
            if element:
                brand = clean_text(element.get_text())
                if brand:
                    return brand
        
        return None
    
    def _extract_sku(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract SKU."""
        import re
        
        selectors = [
            {'class_': re.compile(r'sku', re.I)},
            {'itemprop': 'sku'},
        ]
        
        for selector in selectors:
            element = soup.find(**selector)
            if element:
                sku = clean_text(element.get_text())
                if sku:
                    return sku
        
        return None
    
    def _extract_specifications(self, soup: BeautifulSoup) -> Optional[Dict[str, str]]:
        """Extract technical specifications."""
        import re
        
        specs = {}
        
        # Look for specification tables
        spec_containers = soup.find_all(['table', 'dl', 'div'], 
                                       class_=re.compile(r'spec|technical|attribute', re.I))
        
        for container in spec_containers:
            if container.name == 'table':
                for row in container.find_all('tr'):
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        key = clean_text(cells[0].get_text())
                        value = clean_text(cells[1].get_text())
                        if key and value:
                            specs[key] = value
            
            elif container.name == 'dl':
                dts = container.find_all('dt')
                dds = container.find_all('dd')
                for dt, dd in zip(dts, dds):
                    key = clean_text(dt.get_text())
                    value = clean_text(dd.get_text())
                    if key and value:
                        specs[key] = value
        
        return specs if specs else None
    
    def _extract_features(self, soup: BeautifulSoup) -> Optional[List[str]]:
        """Extract product features."""
        import re
        
        features = []
        
        # Look for feature lists
        feature_lists = soup.find_all(['ul', 'ol'], 
                                     class_=re.compile(r'feature|benefit|highlight', re.I))
        
        for ul in feature_lists:
            for li in ul.find_all('li'):
                feature = clean_text(li.get_text())
                if feature and len(feature) > 5:
                    features.append(feature)
        
        return features[:20] if features else None  # Limit to 20 features
    
    def _extract_stock_status(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract stock availability status."""
        import re
        
        # Look for availability indicators
        patterns = [
            (re.compile(r'in.*stock|available', re.I), 'In Stock'),
            (re.compile(r'out.*of.*stock|unavailable|sold.*out', re.I), 'Out of Stock'),
            (re.compile(r'pre.*order|coming.*soon', re.I), 'Pre-Order'),
        ]
        
        text = soup.get_text()
        for pattern, status in patterns:
            if pattern.search(text):
                return status
        
        return None
    
    def _extract_categories(self, soup: BeautifulSoup) -> Optional[List[str]]:
        """Extract product categories (breadcrumbs)."""
        import re
        
        categories = []
        
        # Look for breadcrumbs
        breadcrumbs = soup.find(['nav', 'div', 'ul'], 
                               class_=re.compile(r'breadcrumb', re.I))
        
        if breadcrumbs:
            for link in breadcrumbs.find_all('a'):
                cat = clean_text(link.get_text())
                if cat and cat.lower() not in ['home', 'inicio']:
                    categories.append(cat)
        
        return categories if categories else None
    
    @staticmethod
    def _extract_brand(brand_data: Any) -> Optional[str]:
        """Extract brand from schema.org data."""
        if isinstance(brand_data, str):
            return brand_data
        elif isinstance(brand_data, dict):
            return brand_data.get('name')
        return None
    
    @staticmethod
    def _parse_offer_price(price: Any) -> Optional[float]:
        """Parse price from offer data."""
        if isinstance(price, (int, float)):
            return float(price)
        elif isinstance(price, str):
            return parse_price(price)
        return None
    
    @staticmethod
    def _parse_availability(availability: Optional[str]) -> Optional[str]:
        """Parse availability from schema.org data."""
        if not availability:
            return None
        
        availability_lower = availability.lower()
        if 'instock' in availability_lower:
            return 'In Stock'
        elif 'outofstock' in availability_lower:
            return 'Out of Stock'
        elif 'preorder' in availability_lower:
            return 'Pre-Order'
        
        return availability

