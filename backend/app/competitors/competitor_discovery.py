import logging
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx

from app.analysis.url_validator import validate_public_url
from app.core.config import get_settings
from app.core.exceptions import AppException

logger = logging.getLogger(__name__)

EXCLUDED_DOMAINS = {
    "wikipedia.org",
    "linkedin.com",
    "facebook.com",
    "instagram.com",
    "youtube.com",
    "twitter.com",
    "x.com",
    "g2.com",
    "capterra.com",
    "trustpilot.com",
    "reddit.com",
    "medium.com",
    "forbes.com",
    "techcrunch.com",
    "crunchbase.com",
}


@dataclass(frozen=True)
class DiscoveredCompetitorCandidate:
    name: str
    website_url: str
    competitor_type: str  # direct | indirect | alternative
    snippet: str
    search_query: str


def _domain_root(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def _is_excluded_domain(url: str, primary_domain: str) -> bool:
    host = _domain_root(url)
    if not host or host == primary_domain or host.endswith(f".{primary_domain}"):
        return True
    return any(host == ex or host.endswith(f".{ex}") for ex in EXCLUDED_DOMAINS)


def _query_serper(query: str, api_key: str, num: int = 8) -> list[dict]:
    resp = httpx.post(
        "https://google.serper.dev/search",
        headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
        json={"q": query, "num": num},
        timeout=12.0,
    )
    resp.raise_for_status()
    data = resp.json()
    return [
        {
            "title": item.get("title", ""),
            "url": item.get("link", ""),
            "snippet": item.get("snippet", ""),
        }
        for item in data.get("organic", [])
    ]


def _query_tavily(query: str, api_key: str, num: int = 8) -> list[dict]:
    resp = httpx.post(
        "https://api.tavily.com/search",
        json={
            "api_key": api_key,
            "query": query,
            "search_depth": "basic",
            "max_results": num,
        },
        timeout=12.0,
    )
    resp.raise_for_status()
    data = resp.json()
    return [
        {
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "snippet": item.get("content", ""),
        }
        for item in data.get("results", [])
    ]


def discover_competitors_via_search(
    business_name: str,
    primary_website_url: str,
    industry: str,
    products_and_services: list[str],
    target_market: str,
    max_results: int = 6,
) -> list[DiscoveredCompetitorCandidate]:
    """Discover direct, indirect, and alternative competitors via configured search API.

    Never invents competitors when SEARCH_API_KEY is missing.
    """
    settings = get_settings()
    if not settings.search_configured:
        raise AppException(
            "SEARCH_API_KEY is not configured in backend/.env. Configure Serper or Tavily, or add competitor URLs manually.",
            status_code=503,
            code="SEARCH_NOT_CONFIGURED",
        )

    primary_domain = _domain_root(primary_website_url)
    product_hint = ", ".join(p for p in products_and_services[:2] if p and p != "Not available")
    market_hint = target_market if target_market and target_market != "Not available" else ""

    queries = [
        (f"{business_name} alternatives {industry}", "alternative"),
        (f"top {industry} companies {product_hint} {market_hint}".strip(), "direct"),
        (f"{industry} platforms for {market_hint or 'businesses'}", "indirect"),
    ]

    candidates: list[DiscoveredCompetitorCandidate] = []
    seen_domains: set[str] = set()

    for query, comp_type in queries:
        try:
            if settings.SEARCH_PROVIDER.lower() == "tavily":
                raw_hits = _query_tavily(query, settings.SEARCH_API_KEY)
            else:
                raw_hits = _query_serper(query, settings.SEARCH_API_KEY)
        except httpx.HTTPError as exc:
            logger.warning("Search provider request failed for '%s': %s", query, exc)
            continue

        for hit in raw_hits:
            raw_url = hit.get("url", "").strip()
            if not raw_url or _is_excluded_domain(raw_url, primary_domain):
                continue
            try:
                safe_url = validate_public_url(raw_url)
            except AppException:
                continue

            parsed = urlparse(safe_url)
            root_homepage = f"{parsed.scheme}://{parsed.netloc}"
            domain = _domain_root(root_homepage)
            if domain in seen_domains:
                continue
            seen_domains.add(domain)

            title = (hit.get("title") or domain).split("|")[0].split("-")[0].strip()[:80]
            candidates.append(
                DiscoveredCompetitorCandidate(
                    name=title or domain,
                    website_url=root_homepage,
                    competitor_type=comp_type,
                    snippet=(hit.get("snippet") or "")[:240],
                    search_query=query,
                )
            )
            if len(candidates) >= max_results:
                return candidates

    return candidates
