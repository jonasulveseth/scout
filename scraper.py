import asyncio
import time
import re
from typing import List, Dict, Any, Optional, Tuple
from urllib.parse import urlparse, urljoin
import requests
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright, Browser, Page
from config import config

class WebScraper:
    """Web scraping functionality for ScoutAI."""
    
    def __init__(self):
        self.browser = None
        self.page = None
        self.playwright = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=True)
        self.page = await self.browser.new_page()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.page:
            await self.page.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    
    def search_duckduckgo(self, query: str, max_results: int = 10) -> List[Dict[str, str]]:
        """Search using Brave Search API for URLs related to the query."""
        try:
            # Use Brave Search API
            results = self._search_brave_api(query, max_results)
            if results:
                return results
            
            # If Brave fails, return empty results
            print("Brave Search API failed, no results found")
            return []
            
        except Exception as e:
            print(f"Error searching: {e}")
            return []
    
    def _search_brave_api(self, query: str, max_results: int) -> List[Dict[str, str]]:
        """Search using Brave Search API."""
        try:
            # Prepare request to Brave Search API
            headers = {
                'Accept': 'application/json',
                'X-Subscription-Token': config.BRAVE_API_KEY
            }
            
            params = {
                'q': query,
                'count': min(max_results, 20),  # Brave API limit
                'search_lang': 'en',
                'ui_lang': 'en-US',
                'safesearch': 'moderate'
            }
            
            response = requests.get(
                config.BRAVE_API_URL,
                headers=headers,
                params=params,
                timeout=15
            )
            
            if response.status_code != 200:
                print(f"Brave Search API failed with status: {response.status_code}")
                return []
            
            data = response.json()
            results = []
            
            # Extract web results from Brave API response
            web_results = data.get('web', {}).get('results', [])
            
            for result in web_results[:max_results]:
                try:
                    title = result.get('title', '')
                    url = result.get('url', '')
                    description = result.get('description', '')
                    
                    if url and url.startswith('http'):
                        results.append({
                            'title': title,
                            'url': url,
                            'snippet': description
                        })
                
                except Exception as e:
                    print(f"Error parsing Brave result: {e}")
                    continue
            
            return results
            
        except Exception as e:
            print(f"Error in Brave Search API: {e}")
            return []
    

    
    async def scrape_url(self, url: str, timeout: int = 30) -> Optional[Dict[str, Any]]:
        """Scrape content from a URL using Playwright."""
        try:
            await self.page.goto(url, timeout=timeout * 1000, wait_until='domcontentloaded')
            
            # Wait a bit for dynamic content
            await asyncio.sleep(2)
            
            # Get page content
            content = await self.page.content()
            title = await self.page.title()
            
            # Extract text content
            text_content = await self.page.evaluate("""
                () => {
                    // Remove script and style elements
                    const scripts = document.querySelectorAll('script, style, nav, header, footer, aside');
                    scripts.forEach(el => el.remove());
                    
                    // Get text content
                    return document.body.innerText || document.body.textContent || '';
                }
            """)
            
            # Clean up text content
            cleaned_text = self._clean_text(text_content)
            
            return {
                'url': url,
                'title': title,
                'content': cleaned_text,
                'html': content,
                'timestamp': time.time()
            }
            
        except Exception as e:
            print(f"Error scraping {url}: {e}")
            return None
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text content."""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove common web elements
        text = re.sub(r'Cookie|Privacy|Terms|Contact|About|Home|Menu', '', text, flags=re.IGNORECASE)
        
        # Remove very short lines
        lines = [line.strip() for line in text.split('\n') if len(line.strip()) > 10]
        
        return '\n'.join(lines).strip()
    
    def chunk_content(self, content: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split content into overlapping chunks."""
        if not content:
            return []
        
        chunks = []
        start = 0
        
        while start < len(content):
            end = start + chunk_size
            
            # Try to break at sentence boundary
            if end < len(content):
                # Look for sentence endings
                for i in range(end, max(start, end - 100), -1):
                    if content[i] in '.!?':
                        end = i + 1
                        break
            
            chunk = content[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap
            if start >= len(content):
                break
        
        return chunks

# Global scraper instance
scraper = WebScraper() 