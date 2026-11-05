import ipaddress
import os
import socket
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain.tools import tool
from tavily import TavilyClient

load_dotenv()


@tool
def web_search(query: str) -> str:
    """Search the web and return titles, URLs and snippets."""
    if not query.strip():
        raise ValueError('Enter a search query.')
    results = TavilyClient(api_key=os.getenv('TAVILY_API_KEY')).search(
        query=query.strip(), max_results=5
    )
    return '\n----\n'.join(
        f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        for r in results['results']
    ) or 'No search results found.'


def public_url(url):
    """Reject local networks and non-web schemes before fetching agent-selected URLs."""
    parsed = urlsplit(url)
    if parsed.scheme not in ('http', 'https') or not parsed.hostname:
        raise ValueError('Use a public HTTP or HTTPS URL.')
    if parsed.username or parsed.password or parsed.port not in (None, 80, 443):
        raise ValueError('Credentials and custom ports are not supported.')
    addresses = socket.getaddrinfo(parsed.hostname, parsed.port or (443 if parsed.scheme == 'https' else 80))
    if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
        raise ValueError('Only public internet addresses are supported.')


@tool
def scrape_url(url: str) -> str:
    """Read a public web page, returning up to 3,000 characters of clean text."""
    try:
        public_url(url)
        # shortcut: DNS is checked before requests resolves it again; use egress filtering for public deployments.
        with requests.get(url, timeout=8, headers={'User-Agent': 'ResearchMind/1.0'},
                          allow_redirects=False, stream=True) as response:
            response.raise_for_status()
            if 300 <= response.status_code < 400:
                raise ValueError('Redirects are not followed. Search for the final public URL.')
            content_type = response.headers.get('Content-Type', '').lower()
            if not any(kind in content_type for kind in ('text/html', 'text/plain', 'application/xhtml+xml')):
                raise ValueError('The URL did not return a text page.')
            body = bytearray()
            for chunk in response.iter_content(65536):
                body.extend(chunk)
                if len(body) > 1_000_000:
                    raise ValueError('The page is too large to read.')
            soup = BeautifulSoup(bytes(body), 'html.parser')
        for tag in soup(['script', 'style', 'nav', 'footer']):
            tag.decompose()
        text = soup.get_text(separator=' ', strip=True)[:3000]
        return text or 'No readable text found at this URL.'
    except (requests.RequestException, ValueError, OSError):
        return 'Could not read this public page. Try another source URL.'

