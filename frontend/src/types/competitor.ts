export interface DiscoveredCandidate {
  name: string;
  website_url: string;
  competitor_type: string;
  snippet: string;
  search_query: string;
}

export interface CompetitorRecord {
  id: string;
  business_id: string;
  name: string;
  website_url: string;
  positioning: string;
  strengths: string[];
  weaknesses: string[];
  differentiation_gap: string;
  threat_score: number;
  crawl_status: string;
  data_provenance: string;
  verified_facts: {
    source_url?: string;
    scraped_at?: string;
    extraction_method?: string;
    page_title?: string;
    meta_description?: string;
    ctas?: string[];
    pricing_available?: string;
    social_media_links?: string[];
    main_keywords?: string[];
  };
  ai_inference: {
    business_description?: string;
    products_and_services?: string[];
    target_audience?: string;
    value_proposition?: string;
    website_messaging?: string;
    content_themes?: string[];
    positioning_differences?: string;
    product_and_service_differences?: string;
    content_marketing_patterns?: string[];
    seo_opportunities?: string[];
    possible_audience_overlap?: string;
    marketing_gaps?: string[];
    model_name?: string;
  };
  created_at: string;
}

export interface PositioningPoint {
  name: string;
  role: "primary_business" | "competitor";
  price_tier_score: number;
  feature_depth_score: number;
  threat_score: number;
}

export interface CompetitorCompareResult {
  business_id: string;
  business_name: string;
  competitor_count: number;
  positioning_chart: PositioningPoint[];
  comparison_matrix: {
    id: string;
    name: string;
    website_url: string;
    positioning: string;
    value_proposition: string;
    pricing_available: string;
    threat_score: number;
    top_strength: string;
    top_weakness: string;
    differentiation_gap: string;
    analyzed_at: string;
  }[];
  marketing_gap_summary: string[];
  seo_opportunity_summary: string[];
}
