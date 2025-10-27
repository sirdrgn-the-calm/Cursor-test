"""Helper utility functions."""
import re
import json
from typing import Optional, Dict, Any
from urllib.parse import urlparse
import tldextract
import validators


def extract_domain(url: str) -> str:
    """Extract domain from URL."""
    extracted = tldextract.extract(url)
    return f"{extracted.domain}.{extracted.suffix}"


def is_valid_url(url: str) -> bool:
    """Check if URL is valid."""
    return validators.url(url) is True


def clean_text(text: Optional[str]) -> Optional[str]:
    """Clean and normalize text."""
    if not text:
        return None
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    return text if text else None


def parse_price(price_str: Optional[str]) -> Optional[float]:
    """Parse price string to float."""
    if not price_str:
        return None
    
    # Remove currency symbols and text
    price_str = re.sub(r'[^\d.,]', '', price_str)
    
    # Handle different decimal separators
    if ',' in price_str and '.' in price_str:
        # Assume format like 1,234.56
        price_str = price_str.replace(',', '')
    elif ',' in price_str:
        # Could be 1,234 or 12,34 (European style)
        parts = price_str.split(',')
        if len(parts[-1]) == 2:
            # Likely European style (12,34)
            price_str = price_str.replace(',', '.')
        else:
            # US style (1,234)
            price_str = price_str.replace(',', '')
    
    try:
        return float(price_str)
    except (ValueError, AttributeError):
        return None


def extract_structured_data(html: str) -> Dict[str, Any]:
    """Extract JSON-LD structured data from HTML."""
    from bs4 import BeautifulSoup
    
    soup = BeautifulSoup(html, 'lxml')
    structured_data = []
    
    # Find all JSON-LD scripts
    scripts = soup.find_all('script', type='application/ld+json')
    
    for script in scripts:
        try:
            data = json.loads(script.string)
            structured_data.append(data)
        except (json.JSONDecodeError, AttributeError):
            continue
    
    # Also check for Open Graph and meta tags
    meta_data = {}
    
    # Open Graph
    og_tags = soup.find_all('meta', property=re.compile(r'^og:'))
    for tag in og_tags:
        property_name = tag.get('property', '').replace('og:', '')
        content = tag.get('content')
        if property_name and content:
            meta_data[f'og_{property_name}'] = content
    
    # Twitter Card
    twitter_tags = soup.find_all('meta', attrs={'name': re.compile(r'^twitter:')})
    for tag in twitter_tags:
        name = tag.get('name', '').replace('twitter:', '')
        content = tag.get('content')
        if name and content:
            meta_data[f'twitter_{name}'] = content
    
    # Standard meta tags
    for meta_name in ['description', 'keywords', 'author']:
        tag = soup.find('meta', attrs={'name': meta_name})
        if tag and tag.get('content'):
            meta_data[meta_name] = tag.get('content')
    
    return {
        'json_ld': structured_data,
        'meta': meta_data
    }


def extract_currency(price_str: Optional[str]) -> Optional[str]:
    """Extract currency symbol from price string."""
    if not price_str:
        return None
    
    currency_symbols = {
        '$': 'USD',
        '€': 'EUR',
        '£': 'GBP',
        '¥': 'JPY',
        '₹': 'INR',
        'USD': 'USD',
        'EUR': 'EUR',
        'GBP': 'GBP',
    }
    
    for symbol, code in currency_symbols.items():
        if symbol in price_str:
            return code
    
    return 'USD'  # Default

