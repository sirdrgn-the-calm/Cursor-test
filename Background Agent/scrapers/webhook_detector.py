"""Webhook and API detection module."""
import re
import json
import logging
from typing import Optional, Dict, Any, List
import requests
from bs4 import BeautifulSoup

from config import settings

logger = logging.getLogger(__name__)


class WebhookDetector:
    """Detects and interacts with webhooks and APIs."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': settings.USER_AGENT
        })
    
    def detect_api(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Detect if the website has a public API.
        
        Returns:
            Dict with API information if found, None otherwise
        """
        logger.info(f"Checking for API at {url}")
        
        # Check common API documentation paths
        api_paths = [
            '/api',
            '/api/v1',
            '/api/v2',
            '/api/products',
            '/rest/api',
            '/graphql',
            '/api-docs',
            '/swagger.json',
            '/openapi.json',
        ]
        
        from urllib.parse import urljoin
        
        for path in api_paths:
            api_url = urljoin(url, path)
            try:
                response = self.session.get(api_url, timeout=settings.REQUEST_TIMEOUT)
                
                if response.status_code == 200:
                    # Check if response is JSON
                    content_type = response.headers.get('Content-Type', '')
                    if 'application/json' in content_type or self._is_json(response.text):
                        logger.info(f"Found API endpoint: {api_url}")
                        return {
                            'type': 'rest_api',
                            'url': api_url,
                            'response': response.json() if self._is_json(response.text) else None
                        }
            except Exception as e:
                logger.debug(f"No API at {api_url}: {e}")
                continue
        
        # Check for GraphQL
        graphql_result = self._check_graphql(url)
        if graphql_result:
            return graphql_result
        
        # Check page source for API endpoints
        api_in_source = self._find_api_in_source(url)
        if api_in_source:
            return api_in_source
        
        return None
    
    def _check_graphql(self, url: str) -> Optional[Dict[str, Any]]:
        """Check for GraphQL endpoint."""
        from urllib.parse import urljoin
        
        graphql_paths = ['/graphql', '/api/graphql', '/gql']
        
        for path in graphql_paths:
            graphql_url = urljoin(url, path)
            
            # Try introspection query
            query = {
                "query": "{ __schema { queryType { name } } }"
            }
            
            try:
                response = self.session.post(
                    graphql_url,
                    json=query,
                    timeout=settings.REQUEST_TIMEOUT
                )
                
                if response.status_code == 200 and 'data' in response.json():
                    logger.info(f"Found GraphQL endpoint: {graphql_url}")
                    return {
                        'type': 'graphql',
                        'url': graphql_url
                    }
            except Exception as e:
                logger.debug(f"No GraphQL at {graphql_url}: {e}")
                continue
        
        return None
    
    def _find_api_in_source(self, url: str) -> Optional[Dict[str, Any]]:
        """Search page source for API endpoint references."""
        try:
            response = self.session.get(url, timeout=settings.REQUEST_TIMEOUT)
            html = response.text
            
            # Look for API URLs in JavaScript
            api_patterns = [
                r'["\']https?://[^"\']*(?:/api/|/rest/)[^"\']*["\']',
                r'apiUrl\s*[=:]\s*["\']([^"\']+)["\']',
                r'API_ENDPOINT\s*[=:]\s*["\']([^"\']+)["\']',
            ]
            
            for pattern in api_patterns:
                matches = re.findall(pattern, html, re.IGNORECASE)
                if matches:
                    # Clean up matches
                    api_url = matches[0].strip('"\'')
                    logger.info(f"Found API reference in source: {api_url}")
                    return {
                        'type': 'rest_api',
                        'url': api_url,
                        'source': 'page_source'
                    }
        
        except Exception as e:
            logger.error(f"Error searching page source: {e}")
        
        return None
    
    def fetch_products_from_api(self, api_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Fetch products from detected API."""
        products = []
        
        try:
            if api_info['type'] == 'rest_api':
                products = self._fetch_rest_api(api_info['url'])
            elif api_info['type'] == 'graphql':
                products = self._fetch_graphql(api_info['url'])
        
        except Exception as e:
            logger.error(f"Error fetching products from API: {e}")
        
        return products
    
    def _fetch_rest_api(self, api_url: str) -> List[Dict[str, Any]]:
        """Fetch products from REST API."""
        products = []
        
        try:
            response = self.session.get(api_url, timeout=settings.REQUEST_TIMEOUT)
            data = response.json()
            
            # Try to extract products from different response structures
            if isinstance(data, list):
                products = data
            elif isinstance(data, dict):
                # Common keys for product lists
                for key in ['products', 'data', 'items', 'results']:
                    if key in data:
                        if isinstance(data[key], list):
                            products = data[key]
                            break
        
        except Exception as e:
            logger.error(f"Error fetching REST API: {e}")
        
        return products
    
    def _fetch_graphql(self, graphql_url: str) -> List[Dict[str, Any]]:
        """Fetch products from GraphQL API."""
        # This would require schema introspection and query building
        # For now, return empty list
        logger.info("GraphQL product fetching not yet implemented")
        return []
    
    @staticmethod
    def _is_json(text: str) -> bool:
        """Check if text is valid JSON."""
        try:
            json.loads(text)
            return True
        except (json.JSONDecodeError, TypeError):
            return False

