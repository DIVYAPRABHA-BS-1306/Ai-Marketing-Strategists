from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.campaigns.caption_generator import regenerate_single_post
from app.campaigns.content_calendar_generator import (
    compute_scheduled_date,
    generate_30_day_content_calendar,
)
from app.campaigns.content_quality_checker import check_calendar_quality
from app.core.exceptions import AppException
from app.db.session import get_db
from app.models.business import Business
from app.models.content_calendar import ContentCalendarItem
from app.models.marketing_strategy import MarketingStrategy
from app.schemas.content import (
    ContentGenerateRequest,
    ContentGenerateResponse,
    ContentItemCreateRequest,
    ContentItemResponse,
    ContentItemUpdateRequest,
)
from app.strategies.context_builder import build_strategy_grounding_context

router = APIRouter(prefix="/api/content", tags=["Content Calendar"])


def _to_item_response(item: ContentCalendarItem) -> ContentItemResponse:
    meta = item.metadata_json or {}
    return ContentItemResponse(
        id=item.id,
        strategy_id=item.strategy_id,
        day_number=item.day_number,
        scheduled_date=item.scheduled_date,
        platform=item.platform,
        content_pillar=meta.get("content_pillar", "General"),
        content_theme=meta.get("content_theme", item.topic),
        content_format=item.content_format,
        post_title=item.topic,
        caption=item.caption_brief,
        relevant_hashtags=meta.get("relevant_hashtags", []),
        cta=item.cta,
        target_persona=item.target_persona_name,
        marketing_objective=meta.get("marketing_objective", item.hook),
        suggested_visual_concept=meta.get("suggested_visual_concept", "Not specified"),
        funnel_stage=item.funnel_stage,
        status=item.status,
        data_provenance=item.data_provenance,
    )


def _get_latest_strategy_for_business(db: Session, business_id: UUID) -> tuple[Business, MarketingStrategy]:
    business = db.get(Business, business_id)
    if business is None:
        raise AppException("Business not found.", status_code=404, code="BUSINESS_NOT_FOUND")

    strategy = (
        db.execute(
            select(MarketingStrategy)
            .where(MarketingStrategy.business_id == business.id)
            .order_by(MarketingStrategy.version.desc())
        )
        .scalars()
        .first()
    )
    if strategy is None:
        raise AppException(
            "Generate a marketing strategy first before creating a 30-day content calendar.",
            status_code=400,
            code="STRATEGY_REQUIRED",
        )
    return business, strategy


@router.post("/generate", response_model=ContentGenerateResponse)
def generate_content_calendar(
    payload: ContentGenerateRequest,
    db: Session = Depends(get_db),
) -> ContentGenerateResponse:
    business, strategy = _get_latest_strategy_for_business(db, payload.business_id)
    grounding_context = build_strategy_grounding_context(db, business)

    pos_json = strategy.brand_positioning_json or {}
    opp_json = strategy.opportunities_json or {}
    platform_json = strategy.platform_strategies_json or {}

    bundle, _ = generate_30_day_content_calendar(
        grounding_context=grounding_context,
        brand_intelligence=pos_json.get("brand_intelligence", {}),
        personas=opp_json.get("personas", []),
        platform_strategies=platform_json,
    )

    quality = check_calendar_quality(bundle.items)

    # Replace any previous generated items for this strategy cleanly
    db.execute(delete(ContentCalendarItem).where(ContentCalendarItem.strategy_id == strategy.id))

    saved_items: list[ContentCalendarItem] = []
    for entry in sorted(bundle.items, key=lambda x: x.day_number):
        row = ContentCalendarItem(
            strategy_id=strategy.id,
            day_number=entry.day_number,
            scheduled_date=compute_scheduled_date(entry.day_number),
            platform=entry.platform,
            content_format=entry.content_format,
            topic=entry.post_title[:240],
            hook=entry.marketing_objective,
            caption_brief=entry.caption,
            cta=entry.cta[:200],
            target_persona_name=entry.target_persona[:140],
            funnel_stage=entry.funnel_stage[:20],
            status="draft",
            data_provenance="ai_synthesized",
            metadata_json={
                "content_pillar": entry.content_pillar,
                "content_theme": entry.content_theme,
                "relevant_hashtags": entry.relevant_hashtags,
                "marketing_objective": entry.marketing_objective,
                "suggested_visual_concept": entry.suggested_visual_concept,
            },
        )
        db.add(row)
        saved_items.append(row)

    db.commit()
    for r in saved_items:
        db.refresh(r)

    return ContentGenerateResponse(
        business_id=business.id,
        strategy_id=strategy.id,
        items=[_to_item_response(r) for r in saved_items],
        quality_report=quality,
    )


@router.get("/calendar/{business_id}", response_model=list[ContentItemResponse])
def get_content_calendar(
    business_id: UUID,
    db: Session = Depends(get_db),
) -> list[ContentItemResponse]:
    _, strategy = _get_latest_strategy_for_business(db, business_id)
    rows = (
        db.execute(
            select(ContentCalendarItem)
            .where(ContentCalendarItem.strategy_id == strategy.id)
            .order_by(ContentCalendarItem.day_number.asc())
        )
        .scalars()
        .all()
    )
    return [_to_item_response(r) for r in rows]


@router.post("/items", response_model=ContentItemResponse)
def create_custom_content_item(
    payload: ContentItemCreateRequest,
    db: Session = Depends(get_db),
) -> ContentItemResponse:
    _, strategy = _get_latest_strategy_for_business(db, payload.business_id)
    row = ContentCalendarItem(
        strategy_id=strategy.id,
        day_number=payload.day_number,
        scheduled_date=payload.scheduled_date or compute_scheduled_date(payload.day_number),
        platform=payload.platform,
        content_format=payload.content_format,
        topic=payload.post_title[:240],
        hook=payload.marketing_objective,
        caption_brief=payload.caption,
        cta=payload.cta[:200],
        target_persona_name=payload.target_persona[:140],
        funnel_stage=payload.funnel_stage[:20],
        status="draft",
        data_provenance="user_created",
        metadata_json={
            "content_pillar": payload.content_pillar,
            "content_theme": payload.content_theme,
            "relevant_hashtags": payload.relevant_hashtags,
            "marketing_objective": payload.marketing_objective,
            "suggested_visual_concept": payload.suggested_visual_concept,
        },
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _to_item_response(row)


@router.put("/{content_id}", response_model=ContentItemResponse)
def update_content_item(
    content_id: UUID,
    payload: ContentItemUpdateRequest,
    db: Session = Depends(get_db),
) -> ContentItemResponse:
    row = db.get(ContentCalendarItem, content_id)
    if row is None:
        raise AppException("Content item not found.", status_code=404, code="CONTENT_NOT_FOUND")

    meta = dict(row.metadata_json or {})
    if payload.post_title is not None:
        row.topic = payload.post_title[:240]
    if payload.caption is not None:
        row.caption_brief = payload.caption
    if payload.cta is not None:
        row.cta = payload.cta[:200]
    if payload.content_format is not None:
        row.content_format = payload.content_format
    if payload.status is not None:
        row.status = payload.status
    if payload.relevant_hashtags is not None:
        meta["relevant_hashtags"] = payload.relevant_hashtags
    if payload.suggested_visual_concept is not None:
        meta["suggested_visual_concept"] = payload.suggested_visual_concept
    row.metadata_json = meta

    db.commit()
    db.refresh(row)
    return _to_item_response(row)


@router.post("/{content_id}/regenerate", response_model=ContentItemResponse)
def regenerate_content_item(
    content_id: UUID,
    db: Session = Depends(get_db),
) -> ContentItemResponse:
    row = db.get(ContentCalendarItem, content_id)
    if row is None:
        raise AppException("Content item not found.", status_code=404, code="CONTENT_NOT_FOUND")

    strategy = db.get(MarketingStrategy, row.strategy_id)
    if strategy is None:
        raise AppException("Associated strategy not found.", status_code=404, code="STRATEGY_NOT_FOUND")

    business = db.get(Business, strategy.business_id)
    if business is None:
        raise AppException("Business not found.", status_code=404, code="BUSINESS_NOT_FOUND")

    existing_titles = (
        db.execute(
            select(ContentCalendarItem.topic).where(ContentCalendarItem.strategy_id == strategy.id)
        )
        .scalars()
        .all()
    )
    brand_voice = ((strategy.brand_positioning_json or {}).get("brand_intelligence") or {}).get(
        "brand_personality", []
    )

    grounding_context = build_strategy_grounding_context(db, business)
    regenerated, _ = regenerate_single_post(
        grounding_context=grounding_context,
        day_number=row.day_number,
        platform=row.platform,
        target_persona=row.target_persona_name,
        existing_titles=list(existing_titles),
        brand_voice=brand_voice,
    )

    row.content_format = regenerated.content_format
    row.topic = regenerated.post_title[:240]
    row.hook = regenerated.marketing_objective
    row.caption_brief = regenerated.caption
    row.cta = regenerated.cta[:200]
    row.funnel_stage = regenerated.funnel_stage[:20]
    row.metadata_json = {
        "content_pillar": regenerated.content_pillar,
        "content_theme": regenerated.content_theme,
        "relevant_hashtags": regenerated.relevant_hashtags,
        "marketing_objective": regenerated.marketing_objective,
        "suggested_visual_concept": regenerated.suggested_visual_concept,
    }
    db.commit()
    db.refresh(row)
    return _to_item_response(row)


@router.delete("/{content_id}")
def delete_content_item(content_id: UUID, db: Session = Depends(get_db)) -> dict:
    row = db.get(ContentCalendarItem, content_id)
    if row is None:
        raise AppException("Content item not found.", status_code=404, code="CONTENT_NOT_FOUND")
    db.delete(row)
    db.commit()
    return {"deleted": True, "id": str(content_id)}
