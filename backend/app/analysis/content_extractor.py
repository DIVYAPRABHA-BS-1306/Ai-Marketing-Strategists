import re
from dataclasses import dataclass, field
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "about_us": ("about", "company", "story", "mission", "team", "who-we-are"),
    "products": ("product", "platform", "features", "solutions", "software"),
    "services": ("service", "consulting", "capabilities", "offerings", "what-we-do"),
    "pricing": ("pricing", "plans", "packages", "tiers", "cost"),
    "contact": ("contact", "support", "get-in-touch", "reach-us"),
}

RESTRICTED_PATH_HINTS = (
    "/login",
    "/signin",
    "/sign-in",
    "/signup",
    "/sign-up",
    "/register",
    "/admin",
    "/account",
    "/dashboard",
    "/checkout",
    "/cart",
    "/wp-admin",
)


@dataclass
class ExtractedPageData:
    url: str
    page_type: str
    extraction_method: str
    title: str
    meta_description: str
    headings: list[str]
    ctas: list[str]
    internal_links: list[dict[str, str]]
    contact_emails: list[str]
    contact_phones: list[str]
    cleaned_text: str
    word_count: int


@dataclass
class CleanedWebsiteBundle:
    root_url: str
    primary_title: str
    primary_meta_description: str
    pages: list[ExtractedPageData] = field(default_factory=list)
    all_headings: list[str] = field(default_factory=list)
    all_ctas: list[str] = field(default_factory=list)
    internal_links: list[dict[str, str]] = field(default_factory=list)
    contact_info: str = "Not available"
    pricing_info: str = "Not available"
    section_texts: dict[str, list[dict[str, str]]] = field(default_factory=dict)


def classify_page_url(url: str, is_homepage: bool = False) -> str:
    if is_homepage:
        return "homepage"
    path = urlparse(url).path.lower()
    for category, hints in CATEGORY_KEYWORDS.items():
        if any(hint in path for hint in hints):
            return category
    return "other"


def is_public_internal_link(base_url: str, href: str) -> str | None:
    if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
        return None
    joined = urljoin(base_url, href)
    base_parsed = urlparse(base_url)
    target_parsed = urlparse(joined)
    if target_parsed.scheme not in {"http", "https"}:
        return None
    if target_parsed.netloc.lower() != base_parsed.netloc.lower():
        return None
    path_lower = target_parsed.path.lower()
    if any(restricted in path_lower for restricted in RESTRICTED_PATH_HINTS):
        return None
    if any(path_lower.endswith(ext) for ext in (".pdf", ".png", ".jpg", ".jpeg", ".svg", ".zip")):
        return None
    clean_url = f"{target_parsed.scheme}://{target_parsed.netloc}{target_parsed.path}"
    return clean_url.rstrip("/") or f"{target_parsed.scheme}://{target_parsed.netloc}"


def extract_page_content(
    html: str,
    url: str,
    extraction_method: str,
    is_homepage: bool = False,
) -> ExtractedPageData:
    soup = BeautifulSoup(html, "html.parser")

    title_tag = soup.find("title")
    og_title = soup.find("meta", property="og:title")
    title = (
        (title_tag.get_text(" ", strip=True) if title_tag else "")
        or (og_title.get("content", "").strip() if og_title else "")
        or "Not available"
    )

    meta_desc_tag = soup.find("meta", attrs={"name": "description"}) or soup.find(
        "meta", property="og:description"
    )
    meta_description = (
        meta_desc_tag.get("content", "").strip() if meta_desc_tag and meta_desc_tag.get("content") else "Not available"
    )

    headings: list[str] = []
    for tag_name in ("h1", "h2", "h3"):
        for h in soup.find_all(tag_name):
            txt = h.get_text(" ", strip=True)
            if txt and txt not in headings:
                headings.append(f"{tag_name.upper()}: {txt}")
            if len(headings) >= 25:
                break

    ctas: list[str] = []
    for el in soup.find_all(["button", "a"]):
        text = el.get_text(" ", strip=True)
        if not text or len(text) > 60:
            continue
        classes = " ".join(el.get("class", [])).lower()
        is_cta_el = el.name == "button" or any(
            kw in classes for kw in ("btn", "button", "cta", "primary")
        ) or any(
            kw in text.lower()
            for kw in ("get started", "book", "demo", "sign up", "free", "contact", "pricing", "start")
        )
        if is_cta_el and text not in ctas:
            ctas.append(text)
        if len(ctas) >= 15:
            break

    internal_links: list[dict[str, str]] = []
    seen_links: set[str] = set()
    for a in soup.find_all("a", href=True):
        clean_link = is_public_internal_link(url, str(a["href"]))
        if not clean_link or clean_link in seen_links:
            continue
        seen_links.add(clean_link)
        anchor = a.get_text(" ", strip=True)[:80] or clean_link
        internal_links.append(
            {
                "url": clean_link,
                "label": anchor,
                "category": classify_page_url(clean_link),
            }
        )

    emails: list[str] = []
    phones: list[str] = []
    for a in soup.find_all("a", href=True):
        href = str(a["href"]).strip()
        if href.startswith("mailto:"):
            email = href.replace("mailto:", "").split("?")[0].strip()
            if email and email not in emails:
                emails.append(email)
        elif href.startswith("tel:"):
            phone = href.replace("tel:", "").strip()
            if phone and phone not in phones:
                phones.append(phone)

    # Remove non-content elements before extracting clean visible text
    for noise in soup(["script", "style", "noscript", "svg", "iframe"]):
        noise.decompose()

    raw_text = soup.get_text(" ", strip=True)
    cleaned_text = re.sub(r"\s+", " ", raw_text).strip()
    words = cleaned_text.split()

    return ExtractedPageData(
        url=url,
        page_type=classify_page_url(url, is_homepage=is_homepage),
        extraction_method=extraction_method,
        title=title,
        meta_description=meta_description,
        headings=headings,
        ctas=ctas,
        internal_links=internal_links[:30],
        contact_emails=emails[:5],
        contact_phones=phones[:5],
        cleaned_text=cleaned_text[:6000],
        word_count=len(words),
    )


def build_cleaned_bundle(root_url: str, pages: list[ExtractedPageData]) -> CleanedWebsiteBundle:
    primary = pages[0] if pages else None
    all_headings: list[str] = []
    all_ctas: list[str] = []
    internal_links: list[dict[str, str]] = []
    seen_links: set[str] = set()
    emails: list[str] = []
    phones: list[str] = []
    section_texts: dict[str, list[dict[str, str]]] = {
        "homepage": [],
        "about_us": [],
        "products": [],
        "services": [],
        "pricing": [],
        "contact": [],
        "other": [],
    }

    for page in pages:
        for h in page.headings:
            if h not in all_headings:
                all_headings.append(h)
        for c in page.ctas:
            if c not in all_ctas:
                all_ctas.append(c)
        for link in page.internal_links:
            if link["url"] not in seen_links:
                seen_links.add(link["url"])
                internal_links.append(link)
        for em in page.contact_emails:
            if em not in emails:
                emails.append(em)
        for ph in page.contact_phones:
            if ph not in phones:
                phones.append(ph)

        bucket = page.page_type if page.page_type in section_texts else "other"
        section_texts[bucket].append({"source_url": page.url, "text": page.cleaned_text[:3000]})

    contact_parts: list[str] = []
    if emails:
        contact_parts.append(f"Emails: {', '.join(emails)}")
    if phones:
        contact_parts.append(f"Phones: {', '.join(phones)}")
    if section_texts["contact"]:
        contact_parts.append(
            f"Contact page ({section_texts['contact'][0]['source_url']}): "
            f"{section_texts['contact'][0]['text'][:400]}"
        )
    contact_info = " | ".join(contact_parts) if contact_parts else "Not available"

    if section_texts["pricing"]:
        pricing_info = (
            f"Source: {section_texts['pricing'][0]['source_url']} — "
            f"{section_texts['pricing'][0]['text'][:800]}"
        )
    else:
        pricing_info = "Not available"

    return CleanedWebsiteBundle(
        root_url=root_url,
        primary_title=primary.title if primary else "Not available",
        primary_meta_description=primary.meta_description if primary else "Not available",
        pages=pages,
        all_headings=all_headings[:35],
        all_ctas=all_ctas[:20],
        internal_links=internal_links[:25],
        contact_info=contact_info,
        pricing_info=pricing_info,
        section_texts=section_texts,
    )
