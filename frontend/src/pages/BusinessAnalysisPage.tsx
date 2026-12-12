import { useEffect, useState, type FormEvent } from "react";
import {
  AlertTriangle,
  Building2,
  CheckCircle2,
  Compass,
  ExternalLink,
  Globe,
  Layers,
  Loader2,
  Sparkles,
  Target,
  Users,
} from "lucide-react";
import { EmptyState } from "@/components/common/EmptyState";
import { ErrorBanner } from "@/components/common/ErrorBanner";
import { PageHeader } from "@/components/common/PageHeader";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import { useWorkspace } from "@/context/WorkspaceContext";
import {
  analyzeBusinessWebsite,
  fetchBusinessAnalysis,
} from "@/services/businessAnalysisService";
import type { WebsiteAnalysisRecord } from "@/types/businessAnalysis";

const ANALYSIS_STEPS = [
  "Validating URL & SSRF security checks",
  "Checking robots.txt & scraping public pages",
  "Cleaning metadata, headings, CTAs & pricing",
  "Synthesizing 13-point audit via Gemini API",
];

export function BusinessAnalysisPage() {
  const { activeBusinessId, activeBusiness, refreshBusinesses } = useWorkspace();
  const [urlInput, setUrlInput] = useState("https://");
  const [loading, setLoading] = useState(false);
  const [loadingExisting, setLoadingExisting] = useState(false);
  const [activeStep, setActiveStep] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [analysis, setAnalysis] = useState<WebsiteAnalysisRecord | null>(null);

  useEffect(() => {
    if (!activeBusinessId) {
      setAnalysis(null);
      return;
    }
    setLoadingExisting(true);
    fetchBusinessAnalysis(activeBusinessId)
      .then((res) => setAnalysis(res))
      .catch(() => setAnalysis(null))
      .finally(() => setLoadingExisting(false));
  }, [activeBusinessId]);

  const handleAnalyze = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    setActiveStep(1);

    const timer = window.setInterval(() => {
      setActiveStep((prev) => (prev < ANALYSIS_STEPS.length ? prev + 1 : prev));
    }, 1800);

    try {
      const result = await analyzeBusinessWebsite(urlInput.trim());
      setActiveStep(ANALYSIS_STEPS.length);
      setAnalysis(result.analysis);
      await refreshBusinesses(result.business.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to analyze website.");
    } finally {
      window.clearInterval(timer);
      setLoading(false);
    }
  };

  const ai = analysis?.ai_analysis;

  return (
    <div className="space-y-6">
      <PageHeader
        title="AI-Powered Website Analysis"
        description={
          activeBusiness
            ? `Viewing saved analysis for ${activeBusiness.name} (${activeBusiness.website_url}) or analyze a new URL.`
            : "Enter any publicly accessible business website URL to extract content and run Gemini strategic analysis."
        }
        provenance="live_api"
      />

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-base">
            <Globe className="h-4 w-4 text-indigo-600" />
            Analyze Public Website
          </CardTitle>
          <CardDescription>
            Respects robots.txt, blocks internal/private networks (SSRF protection), and never
            bypasses login walls.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <form onSubmit={handleAnalyze} className="flex flex-col gap-3 sm:flex-row">
            <Input
              type="url"
              value={urlInput}
              onChange={(e) => setUrlInput(e.target.value)}
              placeholder="https://yourbusiness.com"
              className="flex-1"
              required
              disabled={loading}
            />
            <Button type="submit" disabled={loading} className="shrink-0">
              {loading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>
                  <Sparkles className="h-4 w-4" />
                  Analyse Website
                </>
              )}
            </Button>
          </form>

          {loading && (
            <div className="space-y-2 rounded-xl border border-indigo-100 bg-indigo-50/50 p-4">
              <div className="flex items-center justify-between text-xs font-medium text-indigo-900">
                <span>{ANALYSIS_STEPS[Math.max(0, activeStep - 1)]}</span>
                <span>{Math.round((activeStep / ANALYSIS_STEPS.length) * 100)}%</span>
              </div>
              <Progress value={(activeStep / ANALYSIS_STEPS.length) * 100} />
            </div>
          )}

          {error && <ErrorBanner title="Website Analysis Error" message={error} />}
        </CardContent>
      </Card>

      {loadingExisting ? (
        <Card>
          <CardContent className="flex items-center gap-2 py-8 text-sm text-slate-500">
            <Loader2 className="h-4 w-4 animate-spin" />
            Loading saved website analysis...
          </CardContent>
        </Card>
      ) : analysis && ai ? (
        <div className="space-y-6">
          <Card className="border-indigo-200 bg-gradient-to-br from-white to-indigo-50/30">
            <CardHeader>
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <CardTitle className="flex items-center gap-2 text-xl">
                    <Building2 className="h-5 w-5 text-indigo-600" />
                    {ai.business_name}
                  </CardTitle>
                  <CardDescription className="mt-1">
                    {ai.industry} • {ai.business_category} • {analysis.url}
                  </CardDescription>
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant="success">Live PostgreSQL Record</Badge>
                  {analysis.model_name && <Badge variant="outline">{analysis.model_name}</Badge>}
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="rounded-lg border border-slate-200 bg-white p-4">
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Value Proposition
                </p>
                <p className="mt-1 text-sm font-medium text-slate-900">{ai.value_proposition}</p>
              </div>
              <div className="grid gap-3 text-xs sm:grid-cols-3">
                <div className="rounded-lg bg-slate-50 p-3">
                  <p className="font-semibold text-slate-600">Target Market</p>
                  <p className="mt-0.5 text-slate-900">{ai.target_market}</p>
                </div>
                <div className="rounded-lg bg-slate-50 p-3">
                  <p className="font-semibold text-slate-600">Public Contact Info</p>
                  <p className="mt-0.5 text-slate-900">{analysis.contact_info}</p>
                </div>
                <div className="rounded-lg bg-slate-50 p-3">
                  <p className="font-semibold text-slate-600">Public Pricing Info</p>
                  <p className="mt-0.5 line-clamp-2 text-slate-900">{analysis.pricing_info}</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Layers className="h-4 w-4 text-indigo-600" />
                  Products &amp; Services
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {ai.products_and_services.map((item) => (
                  <div key={item} className="rounded-lg bg-slate-50 px-3 py-2 text-sm text-slate-800">
                    {item}
                  </div>
                ))}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Users className="h-4 w-4 text-indigo-600" />
                  Target Audience &amp; Segments
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {ai.likely_customer_segments.map((seg) => (
                  <div key={seg} className="rounded-lg bg-slate-50 px-3 py-2 text-sm text-slate-800">
                    {seg}
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Compass className="h-4 w-4 text-indigo-600" />
                  Brand Positioning &amp; Tone
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3 text-sm">
                <div>
                  <p className="text-xs font-semibold uppercase text-slate-500">Positioning</p>
                  <p className="mt-1 text-slate-800">{ai.brand_positioning}</p>
                </div>
                <div>
                  <p className="text-xs font-semibold uppercase text-slate-500">
                    Brand Tone &amp; Messaging
                  </p>
                  <p className="mt-1 text-slate-700">{ai.brand_tone_and_messaging}</p>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Target className="h-4 w-4 text-indigo-600" />
                  Unique Selling Propositions (USPs)
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {ai.unique_selling_propositions.map((usp) => (
                  <div
                    key={usp}
                    className="rounded-lg border border-indigo-100 bg-indigo-50/40 px-3 py-2 text-sm text-indigo-950"
                  >
                    {usp}
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>

          <div className="grid gap-6 lg:grid-cols-3">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-emerald-800">
                  <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                  Marketing Strengths
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {ai.existing_marketing_strengths.map((s) => (
                  <div key={s} className="rounded-lg bg-emerald-50/70 p-2.5 text-xs text-emerald-900">
                    {s}
                  </div>
                ))}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-amber-800">
                  <AlertTriangle className="h-4 w-4 text-amber-600" />
                  Marketing Weaknesses
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {ai.potential_marketing_weaknesses.map((w) => (
                  <div key={w} className="rounded-lg bg-amber-50/70 p-2.5 text-xs text-amber-900">
                    {w}
                  </div>
                ))}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-rose-800">
                  <AlertTriangle className="h-4 w-4 text-rose-600" />
                  Website Conversion Gaps
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {ai.website_conversion_gaps.map((g) => (
                  <div key={g} className="rounded-lg bg-rose-50/70 p-2.5 text-xs text-rose-900">
                    {g}
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Extracted Source Pages ({analysis.source_pages.length})</CardTitle>
              <CardDescription>
                Verified public URLs scraped via {analysis.extraction_method}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {analysis.source_pages.map((page) => (
                <div
                  key={page.url}
                  className="flex flex-col justify-between gap-2 rounded-lg border border-slate-200 p-3.5 sm:flex-row sm:items-center"
                >
                  <div className="min-w-0 space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <Badge variant="info" className="uppercase">
                        {page.page_type}
                      </Badge>
                      <Badge variant="outline">{page.extraction_method}</Badge>
                      <span className="text-xs text-slate-500">{page.word_count} words</span>
                    </div>
                    <p className="truncate text-sm font-semibold text-slate-900">{page.title}</p>
                    <a
                      href={page.url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-xs text-indigo-600 hover:underline"
                    >
                      {page.url}
                      <ExternalLink className="h-3 w-3" />
                    </a>
                  </div>
                  <div className="shrink-0 text-xs text-slate-500">
                    {page.ctas.length} CTAs • {page.headings.length} Headings
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>
      ) : (
        <EmptyState
          icon={Globe}
          title="No Website Analysis Selected"
          description="Enter a website URL above to extract public content and generate a 13-point Gemini audit."
        />
      )}
    </div>
  );
}
