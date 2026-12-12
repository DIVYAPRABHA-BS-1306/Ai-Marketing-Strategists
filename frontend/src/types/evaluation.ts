export interface CriterionEvaluation {
  criterion: string;
  score: number;
  max_score: number;
  pct: number;
  reason: string;
  weaknesses: string[];
  improvements: string[];
}

export interface BeforeAfterCriterionDelta {
  criterion: string;
  before_score: number;
  after_score: number;
  max_score: number;
  delta: number;
}

export interface BeforeAfterComparison {
  before_overall_score: number;
  after_overall_score: number;
  overall_delta: number;
  criterion_deltas: BeforeAfterCriterionDelta[];
}

export interface StrategyEvaluationResult {
  evaluation_id: string;
  strategy_id: string;
  business_id: string;
  business_name: string;
  overall_score: number;
  disclaimer: string;
  summary: string;
  criteria: CriterionEvaluation[];
  strategy_strengths: string[];
  missing_elements: string[];
  risk_analysis: string[];
  improvement_recommendations: string[];
  priority_action_list: string[];
  before_after: BeforeAfterComparison | null;
  evaluated_at: string;
}
