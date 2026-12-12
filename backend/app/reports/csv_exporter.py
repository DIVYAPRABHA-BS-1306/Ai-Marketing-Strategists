import csv
from io import StringIO

from app.models.competitor import Competitor
from app.models.content_calendar import ContentCalendarItem
from app.models.marketing_strategy import MarketingStrategy
from app.models.seo_recommendation import SEORecommendation
from app.models.strategy_evaluation import StrategyEvaluation


def export_content_calendar_csv(items: list[ContentCalendarItem]) -> str:
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["Day", "Date", "Platform", "Format", "Title", "Caption", "CTA", "Persona", "Funnel", "Status"]
    )
    for item in items:
        writer.writerow(
            [
                item.day_number,
                item.scheduled_date or "",
                item.platform,
                item.content_format,
                item.topic,
                item.caption_brief,
                item.cta,
                item.target_persona_name,
                item.funnel_stage,
                item.status,
            ]
        )
    return buf.getvalue()


def export_seo_csv(items: list[SEORecommendation]) -> str:
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["Keyword", "Type", "Search Intent", "Funnel Stage", "Volume Band", "Priority", "Landing Page Idea", "Provenance"]
    )
    for kw in items:
        writer.writerow(
            [
                kw.keyword,
                kw.cluster,
                kw.search_intent,
                kw.funnel_stage,
                kw.estimated_volume_band,
                kw.priority_score,
                kw.target_page_idea,
                kw.data_provenance,
            ]
        )
    return buf.getvalue()


def export_competitors_csv(items: list[Competitor]) -> str:
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["Name", "Website URL", "Positioning", "Threat Score", "Strengths", "Weaknesses", "Differentiation Gap"]
    )
    for c in items:
        writer.writerow(
            [
                c.name,
                c.website_url,
                c.positioning,
                c.threat_score,
                "; ".join(c.strengths_json or []),
                "; ".join(c.weaknesses_json or []),
                c.differentiation_gap,
            ]
        )
    return buf.getvalue()


def export_evaluation_csv(evaluation: StrategyEvaluation | None) -> str:
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Criterion", "Score", "Max Score", "Percent", "Reason"])
    if evaluation:
        for c in (evaluation.dimension_scores_json or {}).get("criteria", []):
            writer.writerow(
                [
                    c.get("criterion", ""),
                    c.get("score", 0),
                    c.get("max_score", 0),
                    f"{c.get('pct', 0)}%",
                    c.get("reason", ""),
                ]
            )
    return buf.getvalue()


def export_strategy_summary_csv(strategy: MarketingStrategy | None) -> str:
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Section", "Content"])
    if strategy:
        pos = strategy.brand_positioning_json or {}
        bi = pos.get("brand_intelligence", {})
        writer.writerow(["Version", strategy.version])
        writer.writerow(["Brand Positioning", bi.get("brand_positioning", "Not available")])
        writer.writerow(["USP", bi.get("unique_selling_proposition", "Not available")])
        writer.writerow(["Core Value Proposition", bi.get("core_value_proposition", "Not available")])
        writer.writerow(["Differentiation Strategy", bi.get("differentiation_strategy", "Not available")])
    return buf.getvalue()
