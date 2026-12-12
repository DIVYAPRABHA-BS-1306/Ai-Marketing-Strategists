export interface ExtractedSourcePage {
  url: string;
  page_type: string;
  extraction_method: string;
  title: string;
  meta_description: string;
  headings: string[];
  ctas: string[];
  word_count: number;
}

export interface WebsiteAIAnalysisPayload {
  business_name: string;
  industry: string;
  business_category: string;
  products_and_services: string[];
  target_market: string;
  likely_customer_segments: string[];
  brand_positioning: string;
  unique_selling_propositions: string[];
  brand_tone_and_messaging: string;
  value_proposition: string;
  existing_marketing_strengths: string[];
  potential_marketing_weaknesses: string[];
  website_conversion_gaps: string[];
}

export interface BusinessRecord {
  id: string;
  name: string;
  website_url: string;
  industry: string;
  target_region: string;
  monthly_budget: number;
  currency: string;
  primary_goal: string;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
}

export interface WebsiteAnalysisRecord {
  id: string;
  business_id: string;
  url: string;
  status: string;
  extraction_method: string;
  page_title: string | null;
  meta_description: string | null;
  contact_info: string;
  pricing_info: string;
  headings: string[];
  ctas: string[];
  internal_links: { url: string; label: string; category: string }[];
  source_pages: ExtractedSourcePage[];
  ai_analysis: WebsiteAIAnalysisPayload | null;
  model_name?: string | null;
  data_provenance: string;
  analyzed_at: string;
}

export interface BusinessAnalyzeResult {
  business: BusinessRecord;
  analysis: WebsiteAnalysisRecord;
}
