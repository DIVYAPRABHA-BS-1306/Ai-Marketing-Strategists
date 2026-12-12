import { useEffect, useState, type FormEvent } from "react";
import { ExternalLink, Globe, Loader2, Plus, Search, Swords } from "lucide-react";
import { PositioningComparisonChart } from "@/components/charts/PositioningComparisonChart";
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
  analyzeCompetitors,
  compareCompetitors,
  discoverCompetitors,
  fetchCompetitors,
} from "@/services/competitorService";
import type {
  CompetitorCompareResult,
  CompetitorRecord,
  DiscoveredCandidate,
} from "@/types/competitor";

export function CompetitorIntelligencePage() {
  const { businesses, activeBusinessId, activeBusiness, setActiveBusinessId } = useWorkspace();
  const [manualUrl, setManualUrl] = useState("https://");
  const [candidates, setCandidates] = useState<DiscoveredCandidate[]>([]);
  const [liveCompetitors, setLiveCompetitors] = useState<CompetitorRecord[]>([]);
  const [comparison, setComparison] = useState<CompetitorCompareResult | null>(null);
  const [loadingList, setLoadingList] = useState(false);
  const [loadingAction, setLoadingAction] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setComparison(null);
    setCandidates([]);
    if (!activeBusinessId) {
      setLiveCompetitors([]);
      return;
    }
    setLoadingList(true);
    fetchCompetitors(activeBusinessId)
      .then((rows) => setLiveCompetitors(rows))
      .catch((err) => {
        setLiveCompetitors([]);
        setError(err instanceof Error ? err.message : "Failed to load competitors.");
      })
      .finally(() => setLoadingList(false));
  }, [activeBusinessId]);

  const handleDiscover = async () => {
    if (!activeBusinessId) {
      setError("Analyze a primary business website first on New Business Analysis.");
      return;
    }
    setError(null);
    setLoadingAction("discover");
    try {
      const res = await discoverCompetitors(activeBusinessId);
      setCandidates(res.candidates);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Competitor discovery failed.");
    } finally {
      setLoadingAction(null);
    }
  };

  const handleAnalyzeUrl = async (e: FormEvent) => {
    e.preventDefault();
    if (!activeBusinessId) {
      setError("Analyze a primary business website first on New Business Analysis.");
      return;
    }
    setError(null);
    setLoadingAction("analyze");
    try {
      const added = await analyzeCompetitors(activeBusinessId, [manualUrl.trim()]);
      setLiveCompetitors((prev) => [...added, ...prev]);
      setManualUrl("https://");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Competitor analysis failed.");
    } finally {
      setLoadingAction(null);
    }
  };

  const handleCompare = async () => {
    if (!activeBusinessId) return;
    setError(null);
    setLoadingAction("compare");
    try {
      const result = await compareCompetitors(activeBusinessId);
      setComparison(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Competitor comparison failed.");
    } finally {
      setLoadingAction(null);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Competitor Discovery & Intelligence"
        description={
          activeBusiness
            ? `Benchmarking competitors for ${activeBusiness.name} (${activeBusiness.website_url})`
            : "Discover rivals via search API or add competitor URLs manually."
        }
        provenance="live_api"
        actions={
          <div className="flex flex-wrap gap-2">
            <Button
              variant="outline"
              onClick={() => void handleDiscover()}
              disabled={loadingAction !== null || !activeBusinessId}
            >
              {loadingAction === "discover" ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Search className="h-4 w-4" />
              )}
              Discover Competitors
            </Button>
            {liveCompetitors.length > 0 && (
              <Button onClick={() => void handleCompare()} disabled={loadingAction !== null}>
                {loadingAction === "compare" ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Swords className="h-4 w-4" />
                )}
                Compare All
              </Button>
            )}
          </div>
        }
      />

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Add Competitor Website URL</CardTitle>
          <CardDescription>
            Select your target business and enter any public competitor URL to scrape &amp; benchmark
            with Gemini.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          <form onSubmit={handleAnalyzeUrl} className="flex flex-col gap-3 sm:flex-row">
            <select
              value={activeBusinessId}
              onChange={(e) => setActiveBusinessId(e.target.value)}
              className="h-9 rounded-md border border-input bg-white px-3 text-sm sm:w-64"
            >
              {businesses.length === 0 ? (
                <option value="">No businesses analyzed yet</option>
              ) : (
                businesses.map((b) => (
                  <option key={b.id} value={b.id}>
                    {b.name} ({new Date(b.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })})
                  </option>
                ))
              )}
            </select>
            <div className="relative flex-1">
              <Globe className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-slate-400" />
              <Input
                type="url"
                value={manualUrl}
                onChange={(e) => setManualUrl(e.target.value)}
                placeholder="https://competitor.com"
                className="pl-8"
                required
              />
            </div>
            <Button type="submit" disabled={loadingAction !== null || !activeBusinessId}>
              {loadingAction === "analyze" ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Plus className="h-4 w-4" />
              )}
              Analyze Competitor
            </Button>
          </form>

          {error && <ErrorBanner title="Competitor Engine Notice" message={error} />}

          {candidates.length > 0 && (
            <div className="space-y-2 rounded-xl border border-indigo-100 bg-indigo-50/40 p-3">
              <div className="flex items-center justify-between gap-2">
                <p className="text-xs font-semibold text-indigo-900">
                  Discovered Search Candidates ({candidates.length})
                </p>
                <Button
                  size="sm"
                  disabled={loadingAction !== null || !activeBusinessId}
                  onClick={async () => {
                    if (!activeBusinessId) return;
                    setError(null);
                    setLoadingAction("analyze");
                    try {
                      const urls = candidates.slice(0, 3).map((c) => c.website_url);
                      const added = await analyzeCompetitors(activeBusinessId, urls);
                      setLiveCompetitors((prev) => [...added, ...prev]);
                    } catch (err) {
                      setError(err instanceof Error ? err.message : "Batch analysis failed.");
                    } finally {
                      setLoadingAction(null);
                    }
                  }}
                >
                  Analyze Top 3 Discovered
                </Button>
              </div>
              <div className="grid gap-2 sm:grid-cols-2">
                {candidates.map((cand) => (
                  <div
                    key={cand.website_url}
                    className="flex items-center justify-between gap-2 rounded-lg bg-white p-2.5 text-xs shadow-2xs"
                  >
                    <div className="min-w-0">
                      <p className="truncate font-semibold text-slate-900">{cand.name}</p>
                      <p className="truncate text-slate-500">{cand.website_url}</p>
                    </div>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => setManualUrl(cand.website_url)}
                    >
                      Select
                    </Button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {comparison && (
        <>
          <Card>
            <CardHeader>
              <CardTitle>Positioning Comparison Chart</CardTitle>
              <CardDescription>
                Live positioning map across {comparison.competitor_count} analyzed competitors
              </CardDescription>
            </CardHeader>
            <CardContent>
              <PositioningComparisonChart points={comparison.positioning_chart} />
            </CardContent>
          </Card>

          <Card className="border-indigo-200 bg-indigo-50/30">
            <CardHeader>
              <CardTitle>Marketing &amp; SEO Gap Analysis</CardTitle>
            </CardHeader>
            <CardContent className="grid gap-4 md:grid-cols-2">
              <div>
                <p className="text-xs font-semibold uppercase text-slate-500">Marketing Gaps</p>
                <ul className="mt-2 list-disc space-y-1 pl-4 text-sm text-slate-800">
                  {comparison.marketing_gap_summary.map((g) => (
                    <li key={g}>{g}</li>
                  ))}
                </ul>
              </div>
              <div>
                <p className="text-xs font-semibold uppercase text-slate-500">SEO Opportunities</p>
                <ul className="mt-2 list-disc space-y-1 pl-4 text-sm text-slate-800">
                  {comparison.seo_opportunity_summary.map((s) => (
                    <li key={s}>{s}</li>
                  ))}
                </ul>
              </div>
            </CardContent>
          </Card>
        </>
      )}

      {loadingList ? (
        <Card>
          <CardContent className="flex items-center gap-2 py-8 text-sm text-slate-500">
            <Loader2 className="h-4 w-4 animate-spin" />
            Loading saved competitors...
          </CardContent>
        </Card>
      ) : liveCompetitors.length > 0 ? (
        <div className="grid gap-6 lg:grid-cols-2">
          {liveCompetitors.map((comp) => (
            <Card key={comp.id}>
              <CardHeader>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <CardTitle>{comp.name}</CardTitle>
                    <a
                      href={comp.website_url}
                      target="_blank"
                      rel="noreferrer"
                      className="mt-1 inline-flex items-center gap-1 text-xs text-indigo-600 hover:underline"
                    >
                      {comp.website_url}
                      <ExternalLink className="h-3 w-3" />
                    </a>
                  </div>
                  <Badge variant={comp.threat_score >= 75 ? "warning" : "info"}>
                    Threat {comp.threat_score}/100
                  </Badge>
                </div>
                <Progress value={comp.threat_score} className="mt-2" />
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs">
                  <p className="font-semibold text-slate-700">Verified Crawl Facts</p>
                  <p className="mt-1 text-slate-600">
                    Title: {comp.verified_facts.page_title ?? "Not available"}
                  </p>
                  <p className="text-slate-600">
                    Pricing: {comp.verified_facts.pricing_available ?? "Not available"}
                  </p>
                </div>

                <div className="space-y-2 text-xs">
                  <Badge variant="info">AI Inference</Badge>
                  <p className="text-sm text-slate-700">{comp.positioning}</p>
                  <div className="grid gap-2 sm:grid-cols-2">
                    <div className="rounded-lg bg-emerald-50/70 p-2.5">
                      <p className="font-semibold text-emerald-900">Strengths</p>
                      <ul className="mt-1 list-disc space-y-0.5 pl-4 text-emerald-800">
                        {comp.strengths.map((s) => (
                          <li key={s}>{s}</li>
                        ))}
                      </ul>
                    </div>
                    <div className="rounded-lg bg-amber-50/70 p-2.5">
                      <p className="font-semibold text-amber-900">Weaknesses</p>
                      <ul className="mt-1 list-disc space-y-0.5 pl-4 text-amber-800">
                        {comp.weaknesses.map((w) => (
                          <li key={w}>{w}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                  <p className="text-slate-600">
                    <strong>Marketing Gap:</strong> {comp.differentiation_gap}
                  </p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : (
        <EmptyState
          icon={Swords}
          title="No Competitors Analyzed for This Business Yet"
          description="Click Discover Competitors above or enter a competitor website URL to scrape and benchmark it."
        />
      )}
    </div>
  );
}
