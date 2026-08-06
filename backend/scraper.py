import httpx
from bs4 import BeautifulSoup
import json
import re
from urllib.parse import urlparse
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 GEOAuditor/1.0",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5"
}

class ScrapeResult:
    def __init__(self, target_url: str):
        self.target_url = target_url
        self.final_url = target_url
        self.domain = ""
        self.status_code = 0
        self.html_content = ""
        self.soup: Optional[BeautifulSoup] = None
        self.robots_txt = ""
        self.json_ld_blocks: List[Dict[str, Any]] = []
        self.headings: Dict[str, List[str]] = {"h1": [], "h2": [], "h3": []}
        self.meta_tags: Dict[str, str] = {}
        self.definition_paragraphs: List[str] = []
        self.tables_count = 0
        self.bullet_lists_count = 0
        self.outbound_links: List[str] = []
        self.internal_links: List[str] = []
        self.author_signals: List[str] = []
        self.date_signals: List[str] = []
        self.error: Optional[str] = None

async def scrape_target_website(url: str) -> ScrapeResult:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    res = ScrapeResult(url)
    parsed = urlparse(url)
    res.domain = parsed.netloc or parsed.path.split("/")[0]

    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True, verify=False) as client:
        try:
            resp = await client.get(url, headers=HEADERS)
            res.status_code = resp.status_code
            res.final_url = str(resp.url)
            res.html_content = resp.text
            try:
                res.soup = BeautifulSoup(resp.text, "lxml")
            except Exception:
                res.soup = BeautifulSoup(resp.text, "html.parser")
        except Exception as e:
            logger.error(f"Failed to fetch homepage for {url}: {e}")
            res.error = f"Failed to fetch target URL: {str(e)}"
            return res

        robots_url = f"{parsed.scheme}://{res.domain}/robots.txt"
        try:
            r_resp = await client.get(robots_url, headers=HEADERS)
            if r_resp.status_code == 200:
                res.robots_txt = r_resp.text
        except Exception as e:
            logger.debug(f"robots.txt fetch failed for {robots_url}: {e}")

    if not res.soup:
        return res

    soup = res.soup

    for meta in soup.find_all("meta"):
        name = meta.get("name") or meta.get("property") or meta.get("http-equiv")
        content = meta.get("content")
        if name and content:
            res.meta_tags[name.lower()] = content.strip()

    for h_tag in ["h1", "h2", "h3"]:
        for el in soup.find_all(h_tag):
            text = el.get_text(strip=True)
            if text:
                res.headings[h_tag].append(text)

    for script in soup.find_all("script", type=re.compile(r"application/ld\+json", re.I)):
        try:
            raw = script.string or script.get_text()
            if raw:
                data = json.loads(raw.strip())
                if isinstance(data, dict):
                    res.json_ld_blocks.append(data)
                elif isinstance(data, list):
                    res.json_ld_blocks.extend([d for d in data if isinstance(d, dict)])
        except Exception as e:
            logger.debug(f"JSON-LD parse error: {e}")

    for p in soup.find_all("p"):
        txt = p.get_text(strip=True)
        words = txt.split()
        if 8 <= len(words) <= 35:
            if re.match(r"^[A-Z][a-zA-Z0-9\s,–-]+ (is|are|provides|helps|offers|delivers|builds|enables)", txt):
                res.definition_paragraphs.append(txt)

    res.tables_count = len(soup.find_all("table"))
    res.bullet_lists_count = len(soup.find_all(["ul", "ol"]))

    for a in soup.find_all("a", href=True):
        href = a.get("href", "").strip()
        if href.startswith(("http://", "https://")):
            if res.domain in href:
                res.internal_links.append(href)
            else:
                res.outbound_links.append(href)

    for tag in soup.find_all(["time", "span", "p", "div", "meta"]):
        itemprop = tag.get("itemprop", "")
        if itemprop in ["datePublished", "dateModified"]:
            content = tag.get("content") or tag.get_text(strip=True)
            if content:
                res.date_signals.append(f"{itemprop}: {content}")
        if "author" in str(tag.get("class", "")).lower() or itemprop == "author" or tag.get("rel") == ["author"]:
            txt = tag.get_text(strip=True)
            if txt:
                res.author_signals.append(txt)

    return res
