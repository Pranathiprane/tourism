from urllib.parse import urlparse, urljoin
import time
import requests
from bs4 import BeautifulSoup
from urllib.robotparser import RobotFileParser

def scrape_permitted_page(url, user_agent="TourismStudentProjectBot/1.0", delay=2):
    """Fetch a page only when robots.txt explicitly permits this user agent."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP/HTTPS URLs are supported.")
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = RobotFileParser()
    rp.set_url(robots_url)
    try:
        rp.read()
    except Exception as exc:
        raise PermissionError("Could not verify robots.txt permission; scraping stopped.") from exc
    if not rp.can_fetch(user_agent, url):
        raise PermissionError("robots.txt does not permit scraping this URL.")
    time.sleep(max(1, delay))
    response = requests.get(url, headers={"User-Agent": user_agent}, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    return {
        "title": soup.title.get_text(" ", strip=True) if soup.title else "",
        "headings": [h.get_text(" ", strip=True) for h in soup.select("h1,h2")],
        "links": [urljoin(url, a.get("href")) for a in soup.select("a[href]")[:30]]
    }
