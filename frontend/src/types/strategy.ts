export interface BrandIntelligence {
  brand_positioning: string;
  unique_selling_proposition: string;
  core_value_proposition: string;
  brand_personality: string[];
  brand_messaging: string;
  differentiation_strategy: string;
  evidence_citations: string[];
}

export interface SwotItem {
  point: string;
  evidence_source: string;
  strategic_implication: string;
}

export interface SwotAnalysis {
  strengths: SwotItem[];
  weaknesses: SwotItem[];
  opportunities: SwotItem[];
  threats: SwotItem[];
}

export interface GapItem {
  gap: string;
  evidence_source: string;
  recommended_fix: string;
}

export interface MarketingGapAnalysis {
  missing_marketing_channels: GapItem[];
  weak_brand_messaging: GapItem[];
  content_gaps: GapItem[];
  seo_gaps: GapItem[];
  audience_engagement_opportunities: GapItem[];
  conversion_improvement_opportunities: GapItem[];
}

export interface GeneratedPersona {
  persona_name: string;
  age_range: string;
  occupation: string;
  location: string;
  demographics: string;
  interests: string[];
  pain_points: string[];
  needs: string[];
  buying_motivations: string[];
  online_behaviour: string[];
  preferred_platforms: string[];
  purchase_decision_factors: string[];
  suitable_marketing_messages: string[];
  hypothesis_note: string;
}

export interface MarketingOpportunity {
  opportunity_title: string;
  description: string;
  business_impact_score: number;
  business_impact: string;
  estimated_effort_score: number;
  estimated_effort: string;
  priority: string;
  reasoning: string;
  recommended_next_action: string;
  evidence_source: string;
}

export interface PlatformCommonFields {
  platform: string;
  priority_share_pct: number;
  objective: string;
  target_persona: string;
  recommended_content_formats: string[];
  messaging_direction: string;
  campaign_ideas: string[];
  cta: string;
  suggested_posting_frequency: string;
  kpis: string[];
  reasoning: string;
}

export interface InstagramStrategy extends PlatformCommonFields {
  marketing_objectives: string[];
  target_audience: string;
  content_pillars: string[];
  reels_strategy: string;
  carousel_strategy: string;
  stories_strategy: string;
  engagement_strategy: string;
  hashtag_suggestions: string[];
  cta_recommendations: string[];
}

export interface FacebookStrategy extends PlatformCommonFields {
  marketing_objectives: string[];
  audience_segments: string[];
  community_building_strategy: string;
  post_strategy: string;
  video_strategy: string;
  facebook_ads_recommendations: string[];
  lead_generation_strategy: string;
}

export interface LinkedInStrategy extends PlatformCommonFields {
  b2b_audience_strategy: string;
  thought_leadership_topics: string[];
  professional_content_pillars: string[];
  company_page_strategy: string;
  lead_generation_strategy: string;
  employer_branding_opportunities: string[];
}

export interface GoogleStrategy extends PlatformCommonFields {
  google_search_ads_strategy: string;
  search_intent_targeting: string[];
  google_business_profile_recommendations: string;
  search_campaign_themes: string[];
  landing_page_recommendations: string[];
  conversion_focused_keyword_groups: string[];
}

export interface MultiPlatformStrategy {
  instagram: InstagramStrategy;
  facebook: FacebookStrategy;
  linkedin: LinkedInStrategy;
  google: GoogleStrategy;
}

export interface StrategyBundle {
  strategy_id: string;
  business_id: string;
  business_name: string;
  version: number;
  status: string;
  model_name: string | null;
  brand_intelligence: BrandIntelligence;
  swot_analysis: SwotAnalysis;
  marketing_gaps: MarketingGapAnalysis;
  personas: GeneratedPersona[];
  opportunities: MarketingOpportunity[];
  platform_strategies?: MultiPlatformStrategy | null;
  created_at: string;
}
