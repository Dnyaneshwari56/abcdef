from __future__ import annotations
import hashlib
import time
from typing import Iterable, List
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.common.exceptions import WebDriverException
from . import __package__  # noqa: F401
from ..types import Document

BLOCK_TAGS = {"script", "style", "noscript", "header", "footer", "nav", "aside"}


def _clean_html(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup.find_all(BLOCK_TAGS):
        tag.decompose()
    # Get text from headings, paragraphs, and list items
    texts: List[str] = []
    for tag_name in ["h1", "h2", "h3", "h4", "p", "li"]:
        for el in soup.find_all(tag_name):
            t = el.get_text(" ", strip=True)
            if t:
                texts.append(t)
    return "\n".join(texts)


def make_driver() -> webdriver.Chrome:
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--window-size=1920,1080")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=opts)


def scrape_urls(urls: Iterable[str], delay_sec: float = 1.0) -> List[Document]:
    docs: List[Document] = []
    driver = make_driver()
    try:
        for url in urls:
            try:
                driver.get(url)
                time.sleep(delay_sec)
                # Try to click "accept" cookies banners if obvious
                try:
                    buttons = driver.find_elements(By.TAG_NAME, "button")
                    for b in buttons:
                        label = (b.text or "").lower()
                        if any(w in label for w in ["accept", "agree", "ok"]):
                            b.click()
                            break
                except Exception:
                    pass
                html = driver.page_source
                title = driver.title or url
                text = _clean_html(html)
                if not text:
                    continue
                doc_id = hashlib.sha256(f"{url}".encode()).hexdigest()[:16]
                docs.append(Document(id=doc_id, url=url, title=title, text=text, source=url))
            except WebDriverException:
                continue
    finally:
        driver.quit()
    return docs
