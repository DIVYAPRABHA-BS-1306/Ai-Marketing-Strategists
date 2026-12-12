import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import axios from "axios";
import {
  ArrowRight,
  Award,
  Building2,
  CalendarDays,
  Compass,
  Globe,
  Layers,
  Plus,
  Sparkles,
  Swords,
} from "lucide-react";
import { PlatformDistributionChart } from "@/components/charts/PlatformDistributionChart";
import { SeoOpportunityChart } from "@/components/charts/SeoOpportunityChart";
import { EmptyState } from "@/components/common/EmptyState";
import { ErrorBanner } from "@/components/common/ErrorBanner";
import { MetricCard } from "@/components/common/MetricCard";
import { PageHeader } from "@/components/common/PageHeader";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { useWorkspace } from "@/context/WorkspaceContext";
import { fetchStrategyHistory, type StrategyHistoryResponse } from "@/services/reportService";
import type { BusinessRecord } from "@/types/businessAnalysis";

const API_V1_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";
const BACKEND_ROOT = API_V1_BASE.replace(/\/api\/v1\/?$/, "");

interface DashboardPayload {
  business: BusinessRecord;
  kpis: {
    businesses_analyzed: number;
    competitors_discovered: number;
    strategies_generated: number;
    content_pieces_planned: number;
    overall_strategy_score: number | null;
  };
  website_summary: {
    page_title: string | null;
    cta_count: number;
    headings_count: number;
    source_pages_count: number;
    top_gap: string | null;
  } | null;
  competitors: {
    id: string;
    name: string;
    website_url: string;
    threat_score: number;
    differentiation_gap: string;
  }[];
  platform_distribution: { platform: string; sharePct: number }[];
  upcoming_content: {
    id: string;
    day_number: number;
    platform: string;
    topic: string;
    funnel_stage: string;
    status: string;
  }[];
  seo_keywords: {
    keyword: string;
    priority_score: number;
    estimated_difficulty: number;
  }[];
  campaigns_count: number;
  recommendations: string[];
}

export function OverviewPage() {
  const { activeBusinessId, activeBusiness, loadingBusinesses, businessesError } = useWorkspace();
  const navigate = useNavigate();

  const [dashboard, setDashboard] = useState<DashboardPayload | null>(null);
  const [history, setHistory] = useState<StrategyHistoryResponse | null>(null);
  const [loadingDash, setLoadingDash] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!activeBusinessId) {
      setDashboard(null);
      setHistory(null);
      return;
    }
    setLoadingDash(true);
    setError(null);
    Promise.all([
      axios.get<DashboardPayload>(`${BACKEND_ROOT}/api/business/${activeBusinessId}/dashboard`),
      fetchStrategyHistory(activeBusinessId),
    ])
      .then(([dashRes, histRes]) => {
        setDashboard(dashRes.data);
        setHistory(histRes);
      })
      .catch((err) => {
        setError(err instanceof Error ? err.message : "Failed to load dashboard data.");
      })
      .finally(() => setLoadingDash(false));
  }, [activeBusinessId]);

  if (loadingBusinesses || loadingDash) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-12 w-72" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          {Array.from({ length: 5 }).map((_, idx) => (
            <Skeleton key={idx} className="h-28 w-full rounded-xl" />
          ))}
        </div>
        <div className="grid gap-6 lg:grid-cols-2">
          <Skeleton className="h-72 w-full rounded-xl" />
          <Skeleton className="h-72 w-full rounded-xl" />
        </div>
      </div>
    );
  }

  if (businessesError) {
    return <ErrorBanner title="Backend Connection Error" message={businessesError} />;
  }

  if (!activeBusiness || !dashboard) {
    return (
      <div className="space-y-6">
        <PageHeader
          title="Strategy Overview"
          description="Live PostgreSQL marketing intelligence workspace."
          provenance="live_api"
          actions={
            <Button onClick={() => navigate("/onboarding")}>
              <Plus className="h-4 w-4" />
              Analyze New Website
            </Button>
          }
        />
        <EmptyState
          icon={Sparkles}
          title="No Businesses Analyzed Yet"
          description="Enter a real business website URL to start scraping, competitor benchmarking, and AI strategy generation."
          actionLabel="Analyze First Website"
          onAction={() => navigate("/onboarding")}
        />
      </div>
    );
  }

  const { kpis, website_summary, competitors, platform_distribution, upcoming_content, seo_keywords, recommendations } =
    dashboard;

  return (
    <div className="space-y-6">
      <PageHeader
        title={`${activeBusiness.name} — Strategy Overview`}
        description={`${activeBusiness.industry} • ${activeBusiness.target_region} • ${activeBusiness.website_url}`}
        provenance="live_api"
        actions={
          <Button onClick={() => navigate("/onboarding")}>
            <Plus className="h-4 w-4" />
            Analyze New Website
          </Button>
        }
      />

      {error && <ErrorBanner title="Dashboard Error" message={error} />}

      {/* 5 Live PostgreSQL KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <MetricCard
          title="Businesses Analysed"
          value={kpis.businesses_analyzed}
          subtitle="Saved in PostgreSQL"
          icon={Building2}
        />
        <MetricCard
          title="Competitors Analysed"
          value={kpis.competitors_discovered}
          subtitle="For active business"
          icon={Swords}
          accent="text-violet-600 bg-violet-50"
        />
        <MetricCard
          title="Strategies Generated"
          value={kpis.strategies_generated}
          subtitle="Saved versions"
          icon={Compass}
          accent="text-blue-600 bg-blue-50"
        />
        <MetricCard
          title="Content Pieces Planned"
          value={kpis.content_pieces_planned}
          subtitle="Latest strategy calendar"
          icon={CalendarDays}
          accent="text-emerald-600 bg-emerald-50"
        />
        <MetricCard
          title="Overall Strategy Score"
          value={kpis.overall_strategy_score !== null ? `${kpis.overall_strategy_score}/100` : "Not Evaluated"}
          subtitle="100-point rubric"
          icon={Award}
          accent="text-indigo-700 bg-indigo-50"
        />
      </div>

      {/* Saved Strategy Versions & Historical Evaluation Scores */}
      {history && history.versions.length > 0 && (
        <Card className="border-indigo-200 bg-white">
          <CardHeader className="pb-3">
            <CardTitle>Saved Strategy Versions &amp; Historical Scores</CardTitle>
            <CardDescription>Compare strategy revisions stored in PostgreSQL</CardDescription>
          </CardHeader>
          <CardContent className="grid gap-3 md:grid-cols-3">
            {history.versions.map((ver) => (
              <div key={ver.strategy_id} className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs">
                <div className="flex items-center justify-between">
                  <Badge variant="info">Version {ver.version}</Badge>
                  <span className="font-semibold text-indigo-700">
                    {ver.evaluations[0]
                      ? `Score: ${ver.evaluations[0].overall_score}/100`
                      : "Not evaluated"}
                  </span>
                </div>
                <p className="mt-2 line-clamp-2 text-slate-700">{ver.brand_positioning}</p>
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      {/* Row 1: Website Analysis Summary + Platform Strategy Distribution */}
      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <div>
              <CardTitle className="flex items-center gap-2">
                <Globe className="h-4 w-4 text-indigo-600" />
                Website Analysis Summary
              </CardTitle>
              <CardDescription>{activeBusiness.website_url}</CardDescription>
            </div>
            <Link
              to="/business-analysis"
              className="inline-flex items-center gap-1 text-xs font-medium text-indigo-600 hover:underline"
            >
              Full Audit <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </CardHeader>
          <CardContent className="space-y-4">
            {website_summary ? (
              <>
                <div className="rounded-lg bg-slate-50 p-3">
                  <p className="text-xs font-semibold text-slate-700">Extracted Page Title</p>
                  <p className="mt-0.5 text-sm font-medium text-slate-900">
                    {website_summary.page_title ?? "Not available"}
                  </p>
                </div>
                <div className="grid grid-cols-3 gap-3 text-center">
                  <div className="rounded-lg border border-slate-100 p-2.5">
                    <p className="text-lg font-bold text-slate-900">{website_summary.cta_count}</p>
                    <p className="text-[11px] text-slate-500">CTAs Found</p>
                  </div>
                  <div className="rounded-lg border border-slate-100 p-2.5">
                    <p className="text-lg font-bold text-slate-900">{website_summary.headings_count}</p>
                    <p className="text-[11px] text-slate-500">Headings</p>
                  </div>
                  <div className="rounded-lg border border-slate-100 p-2.5">
                    <p className="text-lg font-bold text-slate-900">{website_summary.source_pages_count}</p>
                    <p className="text-[11px] text-slate-500">Pages Scraped</p>
                  </div>
                </div>
                {website_summary.top_gap && (
                  <p className="text-xs text-slate-600">
                    <strong>Top Conversion Gap:</strong> {website_summary.top_gap}
                  </p>
                )}
              </>
            ) : (
              <p className="text-xs text-slate-500">No website analysis snapshot stored yet.</p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <div>
              <CardTitle className="flex items-center gap-2">
                <Layers className="h-4 w-4 text-indigo-600" />
                Platform Strategy Distribution
              </CardTitle>
              <CardDescription>Channel focus across Instagram, Facebook, LinkedIn, Google</CardDescription>
            </div>
            <Link
              to="/social-media-strategy"
              className="inline-flex items-center gap-1 text-xs font-medium text-indigo-600 hover:underline"
            >
              Playbooks <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </CardHeader>
          <CardContent>
            {platform_distribution.length > 0 ? (
              <PlatformDistributionChart
                data={platform_distribution.map((p) => ({
                  platform: p.platform,
                  sharePct: p.sharePct,
                  priority: "Primary",
                  cadence: "",
                  contentPillars: [],
                  primaryKpi: "",
                  tacticalPlaybook: "",
                  provenance: "live_api",
                }))}
              />
            ) : (
              <p className="py-10 text-center text-xs text-slate-500">
                Generate an AI strategy on Brand Strategy or Social Media Strategy to view channel distribution.
              </p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Row 2: Competitor Comparison + SEO Opportunity Overview */}
      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <div>
              <CardTitle>Competitor Comparison</CardTitle>
              <CardDescription>Analyzed competitors for {activeBusiness.name}</CardDescription>
            </div>
            <Link
              to="/competitor-intelligence"
              className="inline-flex items-center gap-1 text-xs font-medium text-indigo-600 hover:underline"
            >
              Manage Competitors <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </CardHeader>
          <CardContent className="space-y-3">
            {competitors.length > 0 ? (
              competitors.map((comp) => (
                <div key={comp.id} className="rounded-lg border border-slate-100 p-3">
                  <div className="flex items-center justify-between gap-2">
                    <p className="text-sm font-semibold text-slate-900">{comp.name}</p>
                    <Badge variant={comp.threat_score >= 75 ? "warning" : "secondary"}>
                      Threat {comp.threat_score}/100
                    </Badge>
                  </div>
                  <Progress value={comp.threat_score} className="mt-2 h-1.5" />
                  <p className="mt-2 text-xs text-slate-600">{comp.differentiation_gap}</p>
                </div>
              ))
            ) : (
              <p className="py-8 text-center text-xs text-slate-500">
                No competitors analyzed for this business yet. Open Competitor Intelligence to discover or add rivals.
              </p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <div>
              <CardTitle>SEO Opportunity Overview</CardTitle>
              <CardDescription>Priority score vs. estimated difficulty</CardDescription>
            </div>
            <Link
              to="/seo-intelligence"
              className="inline-flex items-center gap-1 text-xs font-medium text-indigo-600 hover:underline"
            >
              SEO Intelligence <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </CardHeader>
          <CardContent>
            {seo_keywords.length > 0 ? (
              <SeoOpportunityChart
                keywords={seo_keywords.map((k, idx) => ({
                  id: String(idx),
                  keyword: k.keyword,
                  cluster: "",
                  intent: "Commercial",
                  funnelStage: "MOFU",
                  estimatedVolumeBand: "",
                  estimatedDifficulty: k.estimated_difficulty,
                  priorityScore: k.priority_score,
                  targetPageIdea: "",
                  provenance: "estimated_benchmark",
                }))}
              />
            ) : (
              <p className="py-10 text-center text-xs text-slate-500">
                Run SEO Intelligence to populate keyword priority metrics.
              </p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Row 3: Upcoming Content Schedule + Priority Recommendations */}
      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <div>
              <CardTitle>Upcoming Content Schedule</CardTitle>
              <CardDescription>Next scheduled posts from 30-day calendar</CardDescription>
            </div>
            <Link
              to="/content-calendar"
              className="inline-flex items-center gap-1 text-xs font-medium text-indigo-600 hover:underline"
            >
              Open Calendar <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </CardHeader>
          <CardContent className="space-y-2.5">
            {upcoming_content.length > 0 ? (
              upcoming_content.map((item) => (
                <div
                  key={item.id}
                  className="flex items-center justify-between gap-3 rounded-lg border border-slate-100 p-3"
                >
                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <Badge variant="outline">Day {item.day_number}</Badge>
                      <span className="text-xs font-medium text-indigo-700">{item.platform}</span>
                    </div>
                    <p className="mt-1 truncate text-sm font-medium text-slate-900">{item.topic}</p>
                  </div>
                  <Badge variant="secondary" className="capitalize">
                    {item.status}
                  </Badge>
                </div>
              ))
            ) : (
              <p className="py-8 text-center text-xs text-slate-500">
                Generate a 30-day calendar on Content Calendar.
              </p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <div>
              <CardTitle>Priority Recommendations</CardTitle>
              <CardDescription>From latest 100-point strategy evaluation</CardDescription>
            </div>
            <Link
              to="/strategy-evaluation"
              className="inline-flex items-center gap-1 text-xs font-medium text-indigo-600 hover:underline"
            >
              Evaluate Strategy <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </CardHeader>
          <CardContent className="space-y-2.5">
            {recommendations.length > 0 ? (
              recommendations.map((rec) => (
                <div key={rec} className="rounded-lg border border-indigo-100 bg-indigo-50/40 p-3 text-xs text-slate-800">
                  {rec}
                </div>
              ))
            ) : (
              <p className="py-8 text-center text-xs text-slate-500">
                Run Strategy Evaluation to generate prioritized action recommendations.
              </p>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
