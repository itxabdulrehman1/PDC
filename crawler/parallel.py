import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading


def _crawl_page(url, base_url, visited, results, lock):
    page_links = []
    page_data = None

    with lock:
        if url in visited:
            return page_links, page_data
        visited.add(url)
    
    print(f"Parallel crawling: {url}")

    try:
        response = requests.get(url, timeout=5)
        status_code = response.status_code
        content_type = response.headers.get('content-type', '')
        size = len(response.content)

        title = "N/A"
        if 'text/html' in content_type:
            soup = BeautifulSoup(response.text, 'html.parser')
            title_tag = soup.find('title')
            if title_tag:
                title = title_tag.text.strip()

            for link in soup.find_all('a', href=True):
                href = link['href']
                full_url = urljoin(base_url, href)
                parsed_full_url = urlparse(full_url)
                parsed_base_url = urlparse(base_url)

                if parsed_full_url.netloc == parsed_base_url.netloc:
                    page_links.append(full_url)
        
        page_data = [url, status_code, size, title]
        with lock:
            results.append(page_data)

    except requests.exceptions.RequestException as e:
        print(f"Error crawling {url}: {e}")
        page_data = [url, "Error", 0, "N/A"]
        with lock:
            results.append(page_data)
    
    return page_links, page_data

def parallel_crawl(seed_url, max_workers=10):
    all_results = []
    visited_urls = set()
    lock = threading.Lock()

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_url = {executor.submit(_crawl_page, seed_url, seed_url, visited_urls, all_results, lock): seed_url}
        
        while future_to_url:
            for future in as_completed(future_to_url):
                url = future_to_url.pop(future)
                try:
                    page_links, _ = future.result()
                    for link in page_links:
                        with lock:
                            if link not in visited_urls:
                                future_to_url[executor.submit(_crawl_page, link, seed_url, visited_urls, all_results, lock)] = link
                except Exception as exc:
                    print(f'{url} generated an exception: {exc}')

    return all_results
