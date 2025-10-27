"""Sitemap parser for discovering product URLs."""
import logging
from typing import List, Set, Optional
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
import xml.etree.ElementTree as ET

from config import settings

logger = logging.getLogger(__name__)


class SitemapParser:
    """Parse sitemaps to discover product pages."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': settings.USER_AGENT
        })
        self.visited_sitemaps: Set[str] = set()
    
    def find_sitemaps(self, url: str) -> List[str]:
        """
        Find sitemap URLs for a website.
        
        Args:
            url: Base URL of the website
            
        Returns:
            List of sitemap URLs
        """
        sitemaps = []
        parsed = urlparse(url)
        base_url = f"{parsed.scheme}://{parsed.netloc}"
        
        # Check robots.txt first
        robots_url = urljoin(base_url, '/robots.txt')
        try:
            response = self.session.get(robots_url, timeout=settings.REQUEST_TIMEOUT)
            if response.status_code == 200:
                for line in response.text.split('\n'):
                    if line.lower().startswith('sitemap:'):
                        sitemap_url = line.split(':', 1)[1].strip()
                        sitemaps.append(sitemap_url)
                        logger.info(f"Found sitemap in robots.txt: {sitemap_url}")
        except Exception as e:
            logger.debug(f"Could not fetch robots.txt: {e}")
        
        # Check common sitemap locations if none found in robots.txt
        if not sitemaps:
            common_locations = [
                '/sitemap.xml',
                '/sitemap_index.xml',
                '/sitemap-index.xml',
                '/sitemap1.xml',
                '/product-sitemap.xml',
                '/products-sitemap.xml',
                '/post-sitemap.xml',
            ]
            
            for location in common_locations:
                sitemap_url = urljoin(base_url, location)
                try:
                    response = self.session.head(sitemap_url, timeout=settings.REQUEST_TIMEOUT)
                    if response.status_code == 200:
                        sitemaps.append(sitemap_url)
                        logger.info(f"Found sitemap at: {sitemap_url}")
                except Exception:
                    continue
        
        return sitemaps
    
    def parse_sitemap(self, sitemap_url: str, recursive: bool = True) -> List[str]:
        """
        Parse sitemap and extract URLs.
        
        Args:
            sitemap_url: URL of the sitemap
            recursive: Whether to follow sitemap index files
            
        Returns:
            List of URLs found in sitemap
        """
        if sitemap_url in self.visited_sitemaps:
            return []
        
        self.visited_sitemaps.add(sitemap_url)
        urls = []
        
        try:
            response = self.session.get(sitemap_url, timeout=settings.REQUEST_TIMEOUT)
            response.raise_for_status()
            
            # Parse XML
            try:
                root = ET.fromstring(response.content)
            except ET.ParseError:
                logger.error(f"Failed to parse sitemap XML: {sitemap_url}")
                return []
            
            # Get namespace
            namespace = self._get_namespace(root.tag)
            ns = {'ns': namespace} if namespace else {}
            
            # Check if it's a sitemap index
            sitemaps = root.findall('.//ns:sitemap/ns:loc' if ns else './/sitemap/loc', ns)
            if sitemaps and recursive:
                logger.info(f"Found sitemap index with {len(sitemaps)} sitemaps")
                for sitemap in sitemaps:
                    child_sitemap_url = sitemap.text.strip()
                    urls.extend(self.parse_sitemap(child_sitemap_url, recursive=True))
            
            # Extract URLs
            url_elements = root.findall('.//ns:url/ns:loc' if ns else './/url/loc', ns)
            for url_element in url_elements:
                url = url_element.text.strip()
                urls.append(url)
            
            logger.info(f"Found {len(urls)} URLs in sitemap: {sitemap_url}")
        
        except Exception as e:
            logger.error(f"Error parsing sitemap {sitemap_url}: {e}")
        
        return urls
    
    def filter_product_urls(self, urls: List[str], keywords: Optional[List[str]] = None) -> List[str]:
        """
        Filter URLs to find likely product pages.
        
        Args:
            urls: List of URLs to filter
            keywords: Optional list of keywords to identify product pages
            
        Returns:
            Filtered list of product URLs
        """
        if keywords is None:
            keywords = [
                '/product/',
                '/products/',
                '/item/',
                '/items/',
                '/p/',
                '/shop/',
                '/store/',
                '/buy/',
                '-p-',
                '/pd/',
                '/dp/',  # Amazon style
            ]
        
        product_urls = []
        
        for url in urls:
            url_lower = url.lower()
            
            # Skip common non-product pages
            if any(skip in url_lower for skip in [
                '/cart', '/checkout', '/account', '/login', '/register',
                '/contact', '/about', '/blog', '/news', '/category',
                '/collection', '/search', '/tag', '/page/'
            ]):
                continue
            
            # Check if URL matches product patterns
            if any(keyword in url_lower for keyword in keywords):
                product_urls.append(url)
        
        logger.info(f"Filtered {len(product_urls)} product URLs from {len(urls)} total URLs")
        return product_urls
    
    def get_all_product_urls(self, base_url: str, max_urls: Optional[int] = None) -> List[str]:
        """
        Get all product URLs from a website.
        
        Args:
            base_url: Base URL of the website
            max_urls: Optional maximum number of URLs to return
            
        Returns:
            List of product URLs
        """
        # Find sitemaps
        sitemaps = self.find_sitemaps(base_url)
        
        if not sitemaps:
            logger.warning(f"No sitemaps found for {base_url}")
            return []
        
        # Parse all sitemaps
        all_urls = []
        for sitemap_url in sitemaps:
            urls = self.parse_sitemap(sitemap_url)
            all_urls.extend(urls)
        
        # Remove duplicates
        all_urls = list(set(all_urls))
        
        # Filter for product URLs
        product_urls = self.filter_product_urls(all_urls)
        
        # Limit if requested
        if max_urls:
            product_urls = product_urls[:max_urls]
        
        return product_urls
    
    @staticmethod
    def _get_namespace(tag: str) -> Optional[str]:
        """Extract namespace from XML tag."""
        match = tag.split('}')[0]
        if match.startswith('{'):
            return match[1:]
        return None

