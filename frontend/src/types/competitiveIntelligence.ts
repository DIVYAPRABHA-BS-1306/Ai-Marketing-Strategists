export interface VerifiedBusinessProfile {
  source_url: string;
  page_title: string;
  meta_description: string;
  pricing_info: string;
  ctas: string[];
  headings_sample: string[];
  extraction_method: string;
}

export interface AnalyzedBusinessSummary {
  label: string;
  business_name: string;
  industry: string;
  value_proposition: string;
  brand_positioning: string;
  usps: string[];
  products_and_services: string[];
  verified_facts: VerifiedBusinessProfile;
}

export interface PositioningRow {
  dimension: string;
  business_a: string;
  business_b: string;
  key_difference: string;
}

export interface CompetitiveAdvantages {
  business_a_strengths: string[];
  business_b_strengths: string[];
  differentiating_factors: string[];
  market_positioning_opportunities: string[];
}

export interface DualCompareResult {
  industry: string;
  target_market: string;
  business_a: AnalyzedBusinessSummary;
  business_b: AnalyzedBusinessSummary;
  positioning_comparison: {
    matrix: PositioningRow[];
    competitive_advantages: CompetitiveAdvantages;
  };
  content_gaps: {
    business_a_themes: string[];
    business_b_themes: string[];
    shared_topics: string[];
    missing_topics: string[];
    untapped_content_opportunities: string[];
    platform_specific_differences: string[];
  };
  seo_gaps: {
    shared_keyword_opportunities: string[];
    unique_keyword_themes: string[];
    missing_keyword_clusters: string[];
    search_intent_opportunities: string[];
    missing_landing_pages: string[];
    content_topic_opportunities: string[];
  };
  audience_overlap: {
    hypothesis_disclaimer: string;
    shared_audience_segments: string[];
    business_a_unique_segments: string[];
    business_b_unique_segments: string[];
    different_pain_points: string[];
    different_purchasing_motivations: string[];
    underserved_audiences: string[];
    business_a_unique_pct: number;
    shared_pct: number;
    business_b_unique_pct: number;
  };
  untapped_opportunities: {
    title: string;
    description: string;
    why_neither_addresses: string;
    recommended_angle: string;
  }[];
}

export interface DifferentiatedStrategyResult {
  target_business_name: string;
  unique_positioning: string;
  underserved_segments_targeted: string[];
  original_content_themes: string[];
  new_seo_opportunities: string[];
  differentiated_campaigns: {
    campaign_name: string;
    platform: string;
    target_segment: string;
    core_angle: string;
    cta: string;
  }[];
  actionable_recommendations: string[];
  originality_note: string;
}
