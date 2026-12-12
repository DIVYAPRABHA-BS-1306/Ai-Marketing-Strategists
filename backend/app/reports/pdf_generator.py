from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.business import Business
from app.models.campaign import Campaign
from app.models.competitor import Competitor
from app.models.content_calendar import ContentCalendarItem
from app.models.customer_persona import CustomerPersona
from app.models.marketing_strategy import MarketingStrategy
from app.models.seo_recommendation import SEORecommendation
from app.models.strategy_evaluation import StrategyEvaluation
from app.models.website_analysis import WebsiteAnalysis


def _p(text: str, style) -> Paragraph:
    return Paragraph(escape(str(text or "Not available")), style)


def generate_strategy_pdf(
    business: Business,
    website_analysis: WebsiteAnalysis | None,
    competitors: list[Competitor],
    personas: list[CustomerPersona],
    strategy: MarketingStrategy | None,
    content_items: list[ContentCalendarItem],
    seo_items: list[SEORecommendation],
    campaigns: list[Campaign],
    evaluation: StrategyEvaluation | None,
) -> bytes:
    """Generate a 15-section executive marketing strategy PDF using ReportLab."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=48,
        rightMargin=48,
        topMargin=48,
        bottomMargin=48,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=colors.HexColor("#1e1b4b"),
        spaceAfter=10,
    )
    h2_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#3730a3"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "BodyTextClean",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#1e293b"),
    )

    pos_json = (strategy.brand_positioning_json or {}) if strategy else {}
    opp_json = (strategy.opportunities_json or {}) if strategy else {}
    plat_json = (strategy.platform_strategies_json or {}) if strategy else {}
    brand_intel = pos_json.get("brand_intelligence", {})
    swot = pos_json.get("swot_analysis", {})
    opportunities = opp_json.get("opportunities", [])

    story = [
        _p(f"Autonomous AI Digital Marketing Strategy Report: {business.name}", title_style),
        _p(f"Website: {business.website_url} | Industry: {business.industry} | Region: {business.target_region}", body_style),
        Spacer(1, 10),
    ]

    # 1. Executive Summary
    story.append(_p("1. Executive Summary", h2_style))
    exec_summary = (
        evaluation.summary
        if evaluation
        else brand_intel.get("brand_positioning")
        or f"Comprehensive marketing intelligence report for {business.name} targeting {business.primary_goal}."
    )
    story.append(_p(exec_summary, body_style))

    # 2. Business Profile
    story.append(_p("2. Business Profile", h2_style))
    biz_table = Table(
        [
            ["Business Name", business.name],
            ["Website", business.website_url],
            ["Industry", business.industry],
            ["Target Region", business.target_region],
            ["Configured Budget", f"{business.currency} {business.monthly_budget:,.2f}"],
            ["Primary Goal", business.primary_goal],
        ],
        colWidths=[140, 370],
    )
    biz_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eef2ff")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.append(biz_table)

    # 3. Website Analysis
    story.append(_p("3. Website Analysis", h2_style))
    if website_analysis:
        ai_web = (website_analysis.extracted_signals_json or {}).get("ai_analysis", {})
        story.append(
            _p(
                f"Page Title: {website_analysis.page_title or 'Not available'} | "
                f"Category: {ai_web.get('business_category', 'Not available')} | "
                f"Extraction: {website_analysis.extraction_method}",
                body_style,
            )
        )
    else:
        story.append(_p("No live website analysis recorded.", body_style))

    # 4. Brand Positioning & 5. USP
    story.append(_p("4. Brand Positioning", h2_style))
    story.append(_p(brand_intel.get("brand_positioning", "Not available"), body_style))

    story.append(_p("5. Unique Selling Proposition", h2_style))
    story.append(_p(brand_intel.get("unique_selling_proposition", "Not available"), body_style))

    # 6. SWOT Analysis
    story.append(_p("6. SWOT Analysis", h2_style))
    for quad in ("strengths", "weaknesses", "opportunities", "threats"):
        items = [x.get("point", "") for x in swot.get(quad, [])][:3]
        story.append(_p(f"{quad.title()}: {', '.join(items) if items else 'Not available'}", body_style))

    # 7. Competitor Analysis
    story.append(_p("7. Competitor Analysis", h2_style))
    if competitors:
        for c in competitors[:5]:
            story.append(
                _p(
                    f"• {c.name} ({c.website_url}) — Threat {c.threat_score}/100 | Gap: {c.differentiation_gap}",
                    body_style,
                )
            )
    else:
        story.append(_p("No competitors analyzed.", body_style))

    # 8. Customer Personas
    story.append(_p("8. Customer Personas (AI-Generated Hypotheses)", h2_style))
    if personas:
        for p in personas[:5]:
            story.append(_p(f"• {p.name} ({p.role_title}): {p.messaging_angle}", body_style))
    else:
        story.append(_p("No customer personas generated.", body_style))

    # 9. Platform-Specific Marketing Strategies
    story.append(_p("9. Platform-Specific Marketing Strategies", h2_style))
    if plat_json:
        for key in ("instagram", "facebook", "linkedin", "google"):
            pdata = plat_json.get(key)
            if pdata:
                story.append(
                    _p(
                        f"• {pdata.get('platform', key.title())} ({pdata.get('priority_share_pct', 0)}%): "
                        f"{pdata.get('objective', '')} | CTA: {pdata.get('cta', '')}",
                        body_style,
                    )
                )
    else:
        story.append(_p("No platform strategies generated.", body_style))

    # 10. 30-Day Content Calendar
    story.append(_p("10. 30-Day Content Calendar Summary", h2_style))
    if content_items:
        for item in content_items[:15]:
            story.append(
                _p(
                    f"Day {item.day_number} [{item.platform} / {item.content_format}]: {item.topic} (Status: {item.status})",
                    body_style,
                )
            )
        if len(content_items) > 15:
            story.append(_p(f"... plus {len(content_items) - 15} additional scheduled days (export CSV for full 30-day table).", body_style))
    else:
        story.append(_p("No content calendar items generated.", body_style))

    # 11. SEO Recommendations
    story.append(_p("11. SEO Recommendations (AI-Estimated / Planning)", h2_style))
    if seo_items:
        for kw in seo_items[:10]:
            story.append(
                _p(
                    f"• {kw.keyword} [{kw.search_intent}, Priority {kw.priority_score}]: {kw.target_page_idea}",
                    body_style,
                )
            )
    else:
        story.append(_p("No SEO recommendations generated.", body_style))

    # 12. Campaign and Budget Plan
    story.append(_p("12. Campaign and Budget Plan", h2_style))
    if campaigns:
        for cmp in campaigns[:6]:
            story.append(
                _p(
                    f"• {cmp.name} ({cmp.channel}) — {business.currency} {cmp.allocated_budget:,.2f} ({cmp.budget_share_pct}%): {cmp.objective}",
                    body_style,
                )
            )
    else:
        story.append(_p("No campaign plans generated.", body_style))

    # 13. Strategy Evaluation Score
    story.append(_p("13. Strategy Evaluation Score", h2_style))
    if evaluation:
        story.append(
            _p(
                f"Overall Internal Quality Score: {evaluation.overall_score}/100. {evaluation.summary}",
                body_style,
            )
        )
    else:
        story.append(_p("Strategy evaluation has not been run yet.", body_style))

    # 14. Competitive Opportunities
    story.append(_p("14. Competitive Opportunities", h2_style))
    if opportunities:
        for opp in opportunities[:5]:
            story.append(
                _p(
                    f"• [{opp.get('priority', 'P1')}] {opp.get('opportunity_title', '')}: {opp.get('recommended_next_action', '')}",
                    body_style,
                )
            )
    else:
        story.append(_p("No prioritized opportunities recorded.", body_style))

    # 15. Final Recommendations & Disclaimer
    story.append(_p("15. Final Recommendations & Provenance Notice", h2_style))
    recs = (evaluation.recommendations_json or {}).get("priority_action_list", []) if evaluation else []
    if recs:
        for r in recs[:5]:
            story.append(_p(f"• {r}", body_style))
    else:
        story.append(_p("Execute top P0 initiatives first, validate personas with customer interviews, and review performance bi-weekly.", body_style))

    story.append(Spacer(1, 10))
    story.append(
        _p(
            "Disclaimer: Metrics labeled as AI-Estimated or planning benchmarks are directional projections and do not guarantee reach, conversions, or revenue.",
            body_style,
        )
    )

    doc.build(story)
    return buffer.getvalue()
