export interface PlannedCampaign {
  campaign_name: string;
  objective: string;
  target_audience: string;
  audience_segment: string;
  platform: string;
  campaign_message: string;
  creative_concept: string;
  cta: string;
  duration_days: number;
  recommended_budget: number;
  funnel_stage: string;
  timeline_phase: string;
  success_kpis: string[];
}

export interface PlatformBudgetAllocation {
  platform: string;
  share_pct: number;
  allocated_budget: number;
  daily_spend_estimate: number;
  allocation_rationale: string;
}

export interface BudgetScenario {
  tier: string;
  total_budget: number;
  daily_spend_estimate: number;
  recommended_focus: string;
  directional_kpi_outlook: string;
}

export interface CampaignTimelinePhase {
  phase: string;
  focus: string;
  key_actions: string[];
}

export interface KpiFrameworkItem {
  funnel_stage: string;
  primary_metrics: string[];
  measurement_note: string;
}

export interface CampaignPlanResult {
  business_id: string;
  business_name: string;
  total_budget: number;
  duration_days: number;
  target_geography: string;
  currency: string;
  disclaimer: string;
  campaigns: PlannedCampaign[];
  budget_allocations: PlatformBudgetAllocation[];
  budget_scenarios: BudgetScenario[];
  campaign_timeline: CampaignTimelinePhase[];
  expected_kpi_framework: KpiFrameworkItem[];
  allocation_assumptions: string[];
}
