from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.analysis.content_extractor import build_cleaned_bundle, extract_page_content
from app.analysis.url_validator import validate_public_url
from app.analysis.website_analyzer import WebsiteAIAnalysis
from app.core.exceptions import AppException
from app.db.base import Base
from app.db.session import get_db
from app.main import app as fastapi_app
import app.models  # noqa: F401


@pytest.mark.parametrize(
    "bad_url",
    [
        "http://localhost:8000",
        "http://127.0.0.1/admin",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.5",
        "http://192.168.1.10",
        "ftp://example.com",
        "https://user:secret@example.com",
    ],
)
def test_ssrf_validator_blocks_unsafe_urls(bad_url: str) -> None:
    with pytest.raises(AppException):
        validate_public_url(bad_url)


def test_content_extractor_cleans_html_and_returns_not_available_when_missing() -> None:
    html = """
    <html>
      <head>
        <title>Acme Cloud Platform</title>
        <meta name="description" content="Workflow automation for finance teams." />
      </head>
      <body>
        <script>console.log("ignore me");</script>
        <nav>
          <a href="/about">About Us</a>
          <a href="/login">Login</a>
          <a href="/admin">Admin</a>
        </nav>
        <h1>Automate Finance Approvals</h1>
        <h2>Built for Speed</h2>
        <button class="btn-primary">Book a Demo</button>
      </body>
    </html>
    """
    page = extract_page_content(html, url="https://acme-example.com", extraction_method="httpx_bs4", is_homepage=True)
    bundle = build_cleaned_bundle("https://acme-example.com", [page])

    assert page.title == "Acme Cloud Platform"
    assert page.meta_description == "Workflow automation for finance teams."
    assert "H1: Automate Finance Approvals" in page.headings
    assert "Book a Demo" in page.ctas
    assert "ignore me" not in page.cleaned_text
    link_urls = [item["url"] for item in page.internal_links]
    assert "https://acme-example.com/about" in link_urls
    assert not any("/login" in u or "/admin" in u for u in link_urls)
    assert bundle.contact_info == "Not available"
    assert bundle.pricing_info == "Not available"


def test_business_analyze_and_fetch_endpoints_for_two_sites(tmp_path) -> None:
    db_path = tmp_path / "phase3_test.db"
    engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db

    sites = [
        ("https://stripe.com", "Stripe", "FinTech Infrastructure"),
        ("https://fastapi.tiangolo.com", "FastAPI", "Developer Framework"),
    ]

    try:
        client = TestClient(fastapi_app)
        for url, biz_name, industry in sites:
            fake_page = extract_page_content(
                f"<html><head><title>{biz_name}</title></head><body><h1>{biz_name}</h1><p>Public site content</p></body></html>",
                url=url,
                extraction_method="httpx_bs4",
                is_homepage=True,
            )
            fake_bundle = build_cleaned_bundle(url, [fake_page])
            fake_ai = WebsiteAIAnalysis(
                business_name=biz_name,
                industry=industry,
                business_category="Technology",
                products_and_services=[f"{biz_name} Core Platform"],
                target_market="Software teams",
                likely_customer_segments=["Developers", "Engineering Leaders"],
                brand_positioning=f"{biz_name} positioning",
                unique_selling_propositions=["Developer-first experience"],
                brand_tone_and_messaging="Clear and technical",
                value_proposition=f"Build faster with {biz_name}",
                existing_marketing_strengths=["Strong documentation"],
                potential_marketing_weaknesses=["Limited enterprise case studies"],
                website_conversion_gaps=["Add interactive ROI calculator"],
            )

            with (
                patch("app.api.routes.business.scrape_public_website", return_value=fake_bundle),
                patch(
                    "app.api.routes.business.analyze_website_with_gemini",
                    return_value=(fake_ai, "gemini-2.5-flash"),
                ),
            ):
                res = client.post("/api/business/analyze", json={"website_url": url})
                assert res.status_code == 200
                data = res.json()
                biz_id = data["business"]["id"]
                assert data["business"]["name"] == biz_name
                assert data["analysis"]["ai_analysis"]["business_name"] == biz_name
                assert data["analysis"]["source_pages"][0]["url"] == url

                get_biz = client.get(f"/api/business/{biz_id}")
                assert get_biz.status_code == 200
                assert get_biz.json()["website_url"] == url

                get_analysis = client.get(f"/api/business/{biz_id}/analysis")
                assert get_analysis.status_code == 200
                assert get_analysis.json()["model_name"] == "gemini-2.5-flash"
    finally:
        fastapi_app.dependency_overrides.clear()
        engine.dispose()
