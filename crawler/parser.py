# crawler/parser.py

from bs4 import BeautifulSoup
from crawler.utils import normalize_url, is_valid_url

def extract_links(html, base_url):
    """Extract all valid links from a page."""
    soup = BeautifulSoup(html, "lxml")
    links = []

    for tag in soup.find_all("a", href=True):
        absolute = normalize_url(base_url, tag['href'])
        if is_valid_url(absolute):
            links.append(absolute)

    return links

def extract_title(html):
    """Extract the <title> of a webpage."""
    soup = BeautifulSoup(html, "lxml")
    if soup.title:
        return soup.title.string.strip()
    return "No Title"
