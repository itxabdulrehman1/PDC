import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

def crawl(seed_url, base_url, visited=None, results=None):
    if visited is None:
        visited = set()
    if results is None:
        results = []

    print(f"DEBUG: Starting crawl for: {seed_url}")
    if seed_url in visited:
        print(f"DEBUG: {seed_url} already visited. Skipping.")
        return results

    visited.add(seed_url)
    print(f"Sequentially crawling: {seed_url}")

    try:
        response = requests.get(seed_url, timeout=5)
        status_code = response.status_code
        content_type = response.headers.get('content-type', '')
        size = len(response.content)
        print(f"DEBUG: Fetched {seed_url} with status: {status_code} and size: {size}")

        title = "N/A"
        if 'text/html' in content_type:
            soup = BeautifulSoup(response.text, 'html.parser')
            title_tag = soup.find('title')
            if title_tag:
                title = title_tag.text.strip()
                print(f"DEBUG: Found title for {seed_url}: {title}")

            # Find all links on the page
            for link in soup.find_all('a', href=True):
                href = link['href']
                full_url = urljoin(base_url, href)
                parsed_full_url = urlparse(full_url)
                parsed_base_url = urlparse(base_url)

                # Only follow links within the same domain
                if parsed_full_url.netloc == parsed_base_url.netloc and full_url not in visited:
                    print(f"DEBUG: Found internal link: {full_url}")
                    crawl(full_url, base_url, visited, results)

        results.append([seed_url, status_code, size, title])
        print(f"DEBUG: Appended result for {seed_url}. Current results count: {len(results)}")

    except requests.exceptions.RequestException as e:
        print(f"DEBUG: Error crawling {seed_url}: {e}")
        results.append([seed_url, "Error", 0, "N/A"])

    print(f"DEBUG: Returning from crawl for {seed_url}. Total results: {len(results)}")
    return results
