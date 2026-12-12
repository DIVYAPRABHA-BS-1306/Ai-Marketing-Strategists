from collections import Counter

from app.schemas.content import ContentQualityReport, GeneratedCalendarEntrySchema


def check_calendar_quality(items: list[GeneratedCalendarEntrySchema]) -> ContentQualityReport:
    """Validate 30-day coverage, topic uniqueness, platform mix, and CTA completeness."""
    warnings: list[str] = []
    total_items = len(items)

    if total_items != 30:
        warnings.append(f"Expected 30 calendar entries, received {total_items}.")

    days_present = {item.day_number for item in items}
    missing_days = [d for d in range(1, 31) if d not in days_present]
    if missing_days:
        warnings.append(f"Missing day numbers: {missing_days[:5]}")

    normalized_titles = [item.post_title.strip().lower() for item in items if item.post_title.strip()]
    unique_titles = set(normalized_titles)
    if len(unique_titles) < len(normalized_titles):
        warnings.append("Duplicate post titles detected; consider regenerating repeated topics.")

    missing_ctas = [item.day_number for item in items if not item.cta.strip()]
    if missing_ctas:
        warnings.append(f"Missing CTA on days: {missing_ctas[:5]}")

    platform_counts = dict(Counter(item.platform for item in items))
    if len(platform_counts) < 2:
        warnings.append("Calendar covers fewer than 2 platforms.")

    return ContentQualityReport(
        is_valid=len(warnings) == 0,
        total_items=total_items,
        unique_topics_count=len(unique_titles),
        platform_distribution=platform_counts,
        warnings=warnings,
    )
