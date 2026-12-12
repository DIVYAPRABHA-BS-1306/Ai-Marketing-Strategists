from app.analysis.website_analyzer import analyze_website_with_gemini
from app.analysis.website_scraper import scrape_public_website
from app.schemas.competitive_intelligence import AnalyzedBusinessSummary, VerifiedBusinessProfile


def analyze_single_business_for_comparison(
    raw_url: str,
    label: str,
) -> tuple[AnalyzedBusinessSummary, dict]:
    """Independently scrape and analyze one public business website for comparison."""
    bundle = scrape_public_website(raw_url)
    ai_result, _ = analyze_website_with_gemini(bundle)

    methods = {p.extraction_method for p in bundle.pages}
    method = "playwright" if "playwright" in methods else "httpx_bs4"

    verified = VerifiedBusinessProfile(
        source_url=bundle.root_url,
        page_title=bundle.primary_title,
        meta_description=bundle.primary_meta_description,
        pricing_info=bundle.pricing_info,
        ctas=bundle.all_ctas[:10],
        headings_sample=bundle.all_headings[:12],
        extraction_method=method,
    )

    summary = AnalyzedBusinessSummary(
        label=label,
        business_name=ai_result.business_name if ai_result.business_name != "Not available" else bundle.primary_title,
        industry=ai_result.industry,
        value_proposition=ai_result.value_proposition,
        brand_positioning=ai_result.brand_positioning,
        usps=ai_result.unique_selling_propositions,
        products_and_services=ai_result.products_and_services,
        verified_facts=verified,
    )

    raw_context = {
        "label": label,
        "summary": summary.model_dump(),
        "ai_details": ai_result.model_dump(),
    }
    return summary, raw_context
