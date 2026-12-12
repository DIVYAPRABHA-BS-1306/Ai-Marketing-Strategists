export type ProvenanceType = "demo_data" | "estimated_benchmark" | "live_api";

export interface BusinessProfile {
  id: string;
  name: string;
  websiteUrl: string;
  industry: string;
  targetRegion: string;
  monthlyBudget: number;
  currency: string;
  primaryGoal: string;
  isDemo: boolean;
  lastAnalyzedAt: string;
}

export interface WebsiteSignalSummary {
  pageTitle: string;
  metaDescription: string;
  h1Count: number;
  h2Count: number;
  ctaCount: number;
  wordCount: number;
  detectedStack: string[];
  socialLinks: string[];
  strengths: string[];
  gaps: string[];
  provenance: ProvenanceType;
}

export interface CompetitorItem {
  id: string;
  name: string;
  websiteUrl: string;
  positioning: string;
  threatScore: number;
  strengths: string[];
  weaknesses: string[];
  differentiationGap: string;
  provenance: ProvenanceType;
}

export interface PersonaItem {
  id: string;
  name: string;
  roleTitle: string;
  segment: string;
  ageRange: string;
  companySize: string;
  goals: string[];
  painPoints: string[];
  objections: string[];
  preferredChannels: string[];
  messagingAngle: string;
  provenance: ProvenanceType;
}

export interface BrandPositioning {
  valueProposition: string;
  positioningStatement: string;
  brandVoice: string[];
  keyDifferentiators: string[];
  messagingPillars: { title: string; description: string }[];
  provenance: ProvenanceType;
}

export interface PlatformStrategyItem {
  platform: string;
  sharePct: number;
  priority: "Primary" | "Secondary" | "Experimental";
  cadence: string;
  contentPillars: string[];
  primaryKpi: string;
  tacticalPlaybook: string;
  provenance: ProvenanceType;
}

export interface ContentCalendarEntry {
  id: string;
  dayNumber: number;
  platform: string;
  format: string;
  topic: string;
  hook: string;
  captionBrief: string;
  cta: string;
  personaName: string;
  funnelStage: "TOFU" | "MOFU" | "BOFU";
  status: "draft" | "approved" | "scheduled";
  provenance: ProvenanceType;
}

export interface SeoKeywordEntry {
  id: string;
  keyword: string;
  cluster: string;
  intent: "Informational" | "Commercial" | "Transactional" | "Navigational";
  funnelStage: "TOFU" | "MOFU" | "BOFU";
  estimatedVolumeBand: string;
  estimatedDifficulty: number;
  priorityScore: number;
  targetPageIdea: string;
  provenance: ProvenanceType;
}

export interface CampaignPlanEntry {
  id: string;
  name: string;
  channel: string;
  funnelStage: "TOFU" | "MOFU" | "BOFU";
  objective: string;
  allocatedBudget: number;
  budgetSharePct: number;
  estimatedRoas: string;
  estimatedLeads: string;
  provenance: ProvenanceType;
}

export interface StrategyEvaluationData {
  overallScore: number;
  summary: string;
  dimensions: {
    dimension: string;
    score: number;
    fullMark: number;
  }[];
  strengths: string[];
  gaps: string[];
  recommendations: {
    id: string;
    title: string;
    impact: "High" | "Medium";
    category: string;
    action: string;
  }[];
  provenance: ProvenanceType;
}

export interface PerformancePoint {
  week: string;
  organicReach: number;
  paidConversions: number;
  engagementRate: number;
}

export interface WorkspaceDataset {
  business: BusinessProfile;
  kpis: {
    businessesAnalyzed: number;
    competitorsDiscovered: number;
    strategiesGenerated: number;
    contentPiecesPlanned: number;
    overallStrategyScore: number;
  };
  recentActivity: {
    id: string;
    action: string;
    module: string;
    timestamp: string;
    status: "completed" | "estimated" | "draft";
  }[];
  performanceTrend: PerformancePoint[];
  websiteAnalysis: WebsiteSignalSummary;
  competitors: CompetitorItem[];
  brandStrategy: BrandPositioning;
  personas: PersonaItem[];
  platformStrategies: PlatformStrategyItem[];
  contentCalendar: ContentCalendarEntry[];
  seoKeywords: SeoKeywordEntry[];
  campaigns: CampaignPlanEntry[];
  evaluation: StrategyEvaluationData;
}
