export type ContentStatus = "draft" | "approved" | "published";

export interface ContentCalendarRecord {
  id: string;
  strategy_id: string;
  day_number: number;
  scheduled_date: string | null;
  platform: string;
  content_pillar: string;
  content_theme: string;
  content_format: string;
  post_title: string;
  caption: string;
  relevant_hashtags: string[];
  cta: string;
  target_persona: string;
  marketing_objective: string;
  suggested_visual_concept: string;
  funnel_stage: string;
  status: ContentStatus;
  data_provenance: string;
}

export interface ContentQualityReport {
  is_valid: boolean;
  total_items: number;
  unique_topics_count: number;
  platform_distribution: Record<string, number>;
  warnings: string[];
}
