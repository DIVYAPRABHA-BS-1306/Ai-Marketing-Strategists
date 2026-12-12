import logging
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

from app.analysis.content_extractor import (
    CleanedWebsiteBundle,
    ExtractedPageData,
    build_cleaned_bundle,
    extract_page_content,
)
from app.analysis.url_validator import (
    MAX_REDIRECTS,
    REQUEST_TIMEOUT_SECONDS,
    USER_AGENT,
    check_robots_txt,
    validate_and_probe_website,
    validate_public_url,
)
from app.core.exceptions import AppException

logger = logging.getLogger(__name__)

MAX_SUBPAGES = 4
MIN_STATIC_WORD_COUNT = 80
PRIORITY_CATEGORIES = ("about_us", "products", "services", "pricing", "contact")


def _fetch_html_httpx(url: str) -> tuple[str, str]:
    """Fetch HTML safely with manual SSRF-validated redirects."""
    current_url = url
    with httpx.Client(
        timeout=REQUEST_TIMEOUT_SECONDS,
        follow_redirects=False,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
    ) as client:
        for _ in range(MAX_REDIRECTS + 1):
            resp = client.get(current_url)
            if resp.status_code in {301, 302, 303, 307, 308}:
                location = resp.headers.get("location")
                if not location:
                    break
                current_url = validate_public_url(urljoin(current_url, location))
                continue
            if resp.status_code in {401, 403}:
                raise AppException(
                    f"Access blocked by website (HTTP {resp.status_code}).",
                    status_code=403,
                    code="WEBSITE_BLOCKED",
                )
            if resp.status_code >= 400:
                raise AppException(
                    f"Website returned HTTP {resp.status_code}.",
                    status_code=400,
                    code="WEBSITE_HTTP_ERROR",
                )
            return current_url, resp.text
    raise AppException("Too many redirects while fetching website.", status_code=400, code="TOO_MANY_REDIRECTS")


def _looks_like_js_shell(html: str) -> bool:
    soup = BeautifulSoup(html, "html.parser")
    for noise in soup(["script", "style", "noscript", "svg"]):
        noise.decompose()
    text = soup.get_text(" ", strip=True)
    word_count = len(text.split())
    lowered = html.lower()
    has_spa_root = any(marker in lowered for marker in ('id="root"', 'id="__next"', 'id="app"'))
    return word_count < MIN_STATIC_WORD_COUNT and (has_spa_root or word_count < 30)


def _fetch_html_playwright(url: str) -> str | None:
    """Render JS-heavy public pages with Playwright Chromium if available."""
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                context = browser.new_context(user_agent=USER_AGENT)
                page = context.new_page()
                page.goto(url, wait_until="networkidle", timeout=15000)
                return page.content()
            finally:
                browser.close()
    except Exception as exc:  # noqa: BLE001
        logger.warning("Playwright rendering fallback unavailable/failed for %s: %s", url, exc)
        return None


def _scrape_single_page(url: str, is_homepage: bool = False) -> ExtractedPageData:
    final_url, html = _fetch_html_httpx(url)
    method = "httpx_bs4"

    if _looks_like_js_shell(html):
        rendered_html = _fetch_html_playwright(final_url)
        if rendered_html:
            html = rendered_html
            method = "playwright"

    return extract_page_content(html=html, url=final_url, extraction_method=method, is_homepage=is_homepage)


def scrape_public_website(raw_url: str) -> CleanedWebsiteBundle:
    """Validate, probe, and scrape public homepage + key informational subpages."""
    target = validate_and_probe_website(raw_url)
    homepage = _scrape_single_page(target.final_url, is_homepage=True)
    pages: list[ExtractedPageData] = [homepage]

    # Select up to MAX_SUBPAGES public informational pages (one per priority category first)
    candidate_urls: list[str] = []
    for category in PRIORITY_CATEGORIES:
        for link in homepage.internal_links:
            if link["category"] == category and link["url"] not in candidate_urls:
                candidate_urls.append(link["url"])
                break
        if len(candidate_urls) >= MAX_SUBPAGES:
            break

    for sub_url in candidate_urls:
        try:
            validated_sub = validate_public_url(sub_url)
            if not check_robots_txt(validated_sub):
                continue
            sub_page = _scrape_single_page(validated_sub, is_homepage=False)
            pages.append(sub_page)
        except Exception as exc:  # noqa: BLE001
            logger.info("Skipping subpage %s: %s", sub_url, exc)

    return build_cleaned_bundle(root_url=target.final_url, pages=pages)
