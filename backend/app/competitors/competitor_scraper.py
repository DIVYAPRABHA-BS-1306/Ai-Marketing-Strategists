import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from app.analysis.website_scraper import _fetch_html_httpx, scrape_public_website

SOCIAL_DOMAINS = (
    "linkedin.com",
    "twitter.com",
    "x.com",
    "instagram.com",
    "youtube.com",
    "facebook.com",
    "tiktok.com",
)

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "your", "from", "are", "you", "our",
    "can", "will", "not", "all", "more", "into", "about", "home", "page", "learn",
    "get", "how", "what", "why", "who", "use", "using", "built", "build", "platform",
}


@dataclass
class CompetitorScrapedFacts:
    source_url: str
    scraped_at: str
    extraction_method: str
    page_title: str
    meta_description: str
    headings: list[str]
    ctas: list[str]
    pricing_available: str
    social_media_links: list[str]
    main_keywords: list[str]
    summarized_context: str
    source_pages: list[str]


def _extract_social_links(url: str) -> list[str]:
    """Extract social media profile URLs from the competitor homepage without copying copy."""
    try:
        _, html = _fetch_html_httpx(url)
    except Exception:  # noqa: BLE001
        return []
    soup = BeautifulSoup(html, "html.parser")
    links: list[str] = []
    for a in soup.find_all("a", href=True):
        href = str(a["href"]).strip()
        host = (urlparse(href).hostname or "").lower()
        if any(dom in host for dom in SOCIAL_DOMAINS) and href not in links:
            links.append(href)
        if len(links) >= 8:
            break
    return links


def _extract_topic_keywords(headings: list[str], title: str, description: str) -> list[str]:
    text = f"{title} {description} {' '.join(headings)}".lower()
    tokens = re.findall(r"[a-z]{4,}", text)
    filtered = [t for t in tokens if t not in STOPWORDS]
    return [word for word, _ in Counter(filtered).most_common(10)]


def scrape_competitor_website(raw_url: str) -> CompetitorScrapedFacts:
    """Scrape public competitor pages and return verified metadata + summarized context."""
    bundle = scrape_public_website(raw_url)
    social_links = _extract_social_links(bundle.root_url)
    main_keywords = _extract_topic_keywords(
        bundle.all_headings, bundle.primary_title, bundle.primary_meta_description
    )

    methods = {p.extraction_method for p in bundle.pages}
    method = "playwright" if "playwright" in methods else "httpx_bs4"

    pricing_pages = [p.url for p in bundle.pages if p.page_type == "pricing"]
    if pricing_pages:
        pricing_available = f"Public pricing page detected ({pricing_pages[0]})"
    elif bundle.pricing_info != "Not available":
        pricing_available = "Pricing details detected on public page"
    else:
        pricing_available = "Not available"

    # Build concise, non-verbatim analytical context for Gemini
    excerpt_parts = [
        f"[{p.page_type.upper()} | {p.url}] Title: {p.title} | Summary: {p.cleaned_text[:1200]}"
        for p in bundle.pages
    ]

    return CompetitorScrapedFacts(
        source_url=bundle.root_url,
        scraped_at=datetime.now(timezone.utc).isoformat(),
        extraction_method=method,
        page_title=bundle.primary_title,
        meta_description=bundle.primary_meta_description,
        headings=bundle.all_headings[:20],
        ctas=bundle.all_ctas[:12],
        pricing_available=pricing_available,
        social_media_links=social_links,
        main_keywords=main_keywords,
        summarized_context="\n".join(excerpt_parts)[:6500],
        source_pages=[p.url for p in bundle.pages],
    )
