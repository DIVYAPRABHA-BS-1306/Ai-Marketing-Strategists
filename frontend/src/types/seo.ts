export interface KeywordRecommendation {
  keyword: string;
  keyword_type: string;
  search_intent: string;
  funnel_stage: string;
  relevance_score: number;
  competition_assessment: string;
  estimated_volume_band: string;
  estimated_difficulty: number;
  priority_score: number;
  business_relevance: string;
  suggested_landing_page: string;
}

export interface SeoContentGap {
  competitor_covered_topics: string[];
  missing_landing_pages: string[];
  missing_educational_articles: string[];
  long_tail_opportunities: string[];
  local_search_opportunities: string[];
}

export interface ContentTopicSuggestion {
  blog_title: string;
  target_keyword: string;
  article_outline: string[];
  seo_headings: string[];
  meta_title: string;
  meta_description: string;
  suggested_url: string;
}

export interface SeoActionItem {
  category: string;
  priority: string;
  recommendation: string;
  evidence_source: string;
  expected_impact: string;
}

export interface SeoIntelligenceResult {
  business_id: string;
  business_name: string;
  metrics_source: string;
  metrics_disclaimer: string;
  keywords: KeywordRecommendation[];
  content_gaps: SeoContentGap;
  content_topics: ContentTopicSuggestion[];
  action_plan: SeoActionItem[];
}
