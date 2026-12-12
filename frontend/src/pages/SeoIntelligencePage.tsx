import { useEffect, useState } from "react";
import { Info, Loader2, Search, Sparkles } from "lucide-react";
import { SeoIntentChart } from "@/components/charts/SeoIntentChart";
import { SeoOpportunityChart } from "@/components/charts/SeoOpportunityChart";
import { EmptyState } from "@/components/common/EmptyState";
import { ErrorBanner } from "@/components/common/ErrorBanner";
import { PageHeader } from "@/components/common/PageHeader";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useWorkspace } from "@/context/WorkspaceContext";
import { fetchSeoIntelligence, runSeoAnalysis } from "@/services/seoService";
import type { SeoIntelligenceResult } from "@/types/seo";

export function SeoIntelligencePage() {
  const { businesses, activeBusinessId, setActiveBusinessId, searchQuery } = useWorkspace();
  const [liveSeo, setLiveSeo] = useState<SeoIntelligenceResult | null>(null);
  const [intentFilter, setIntentFilter] = useState("ALL");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!activeBusinessId) {
      setLiveSeo(null);
      return;
    }
    fetchSeoIntelligence(activeBusinessId)
      .then(setLiveSeo)
      .catch(() => setLiveSeo(null));
  }, [activeBusinessId]);

  const handleRunSeo = async () => {
    if (!activeBusinessId) {
      setError("Analyze a primary business website first on New Business Analysis.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const result = await runSeoAnalysis(activeBusinessId);
      setLiveSeo(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "SEO analysis failed.");
    } finally {
      setLoading(false);
    }
  };

  const keywords = liveSeo?.keywords ?? [];
  const filtered = keywords.filter((kw) => {
    const matchesIntent = intentFilter === "ALL" || kw.search_intent === intentFilter;
    const q = searchQuery.trim().toLowerCase();
    const matchesQ =
      !q ||
      kw.keyword.toLowerCase().includes(q) ||
      kw.keyword_type.toLowerCase().includes(q);
    return matchesIntent && matchesQ;
  });

  const intentCounts = Object.entries(
    filtered.reduce<Record<string, number>>((acc, k) => {
      acc[k.search_intent] = (acc[k.search_intent] ?? 0) + 1;
      return acc;
    }, {})
  ).map(([intent, count]) => ({ intent, count }));

  const chartKeywords = filtered.map((k, idx) => ({
    id: String(idx),
    keyword: k.keyword,
    cluster: k.keyword_type,
    intent: "Commercial" as const,
    funnelStage: "MOFU" as const,
    estimatedVolumeBand: k.estimated_volume_band,
    estimatedDifficulty: k.estimated_difficulty,
    priorityScore: k.priority_score,
    targetPageIdea: k.suggested_landing_page,
    provenance: "estimated_benchmark" as const,
  }));

  return (
    <div className="space-y-6">
      <PageHeader
        title="SEO Intelligence Engine"
        description="Keyword research, competitor content gaps, SEO topic briefs, and prioritized action plan."
        provenance={liveSeo?.metrics_source === "live_seo_provider" ? "live_api" : "estimated_benchmark"}
        actions={
          <Button onClick={() => void handleRunSeo()} disabled={loading || !activeBusinessId}>
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
            Run SEO Intelligence
          </Button>
        }
      />

      <Card>
        <CardContent className="flex flex-col justify-between gap-3 p-4 sm:flex-row sm:items-center">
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
          <div className="flex flex-wrap gap-1.5">
            {["ALL", "Transactional", "Commercial", "Informational"].map((intent) => (
              <Button
                key={intent}
                size="sm"
                variant={intentFilter === intent ? "default" : "outline"}
                onClick={() => setIntentFilter(intent)}
              >
                {intent}
              </Button>
            ))}
          </div>
        </CardContent>
      </Card>

      {liveSeo && (
        <div className="flex items-start gap-2.5 rounded-xl border border-indigo-100 bg-indigo-50/60 p-3.5 text-xs text-indigo-950">
          <Info className="mt-0.5 h-4 w-4 shrink-0 text-indigo-600" />
          <p>{liveSeo.metrics_disclaimer}</p>
        </div>
      )}

      {error && <ErrorBanner title="SEO Analysis Error" message={error} />}

      {!liveSeo ? (
        <EmptyState
          icon={Search}
          title="No SEO Intelligence Generated Yet"
          description="Select your analyzed business above and click Run SEO Intelligence to research keywords, content gaps, and action plans."
        />
      ) : filtered.length === 0 ? (
        <EmptyState
          icon={Search}
          title="No Matching Keywords"
          description="Reset your search or intent filter to view all generated keywords."
          actionLabel="Show All Intents"
          onAction={() => setIntentFilter("ALL")}
        />
      ) : (
        <>
          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Search Intent Distribution</CardTitle>
                <CardDescription>Breakdown across Commercial, Transactional, and Informational</CardDescription>
              </CardHeader>
              <CardContent>
                <SeoIntentChart intents={intentCounts} />
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Keyword Priority Chart</CardTitle>
                <CardDescription>Priority score vs. estimated difficulty</CardDescription>
              </CardHeader>
              <CardContent>
                <SeoOpportunityChart keywords={chartKeywords} />
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Keyword Recommendations ({filtered.length})</CardTitle>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              <table className="w-full min-w-[760px] text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 uppercase text-slate-500">
                    <th className="py-2.5 pr-4">Keyword</th>
                    <th className="py-2.5 pr-4">Type</th>
                    <th className="py-2.5 pr-4">Intent</th>
                    <th className="py-2.5 pr-4">Volume / Results</th>
                    <th className="py-2.5 pr-4">Competition (Est.)</th>
                    <th className="py-2.5 pr-4">Priority</th>
                    <th className="py-2.5">Suggested Landing Page</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {filtered.map((kw) => (
                    <tr key={kw.keyword} className="hover:bg-slate-50/70">
                      <td className="py-3 pr-4 font-semibold text-slate-900">{kw.keyword}</td>
                      <td className="py-3 pr-4">
                        <Badge variant="outline">{kw.keyword_type}</Badge>
                      </td>
                      <td className="py-3 pr-4">{kw.search_intent}</td>
                      <td className="py-3 pr-4 text-slate-600">{kw.estimated_volume_band}</td>
                      <td className="py-3 pr-4 text-slate-600">{kw.competition_assessment}</td>
                      <td className="py-3 pr-4">
                        <Badge variant={kw.priority_score >= 85 ? "success" : "info"}>
                          {kw.priority_score}
                        </Badge>
                      </td>
                      <td className="py-3 text-slate-600">{kw.suggested_landing_page}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Competitor Keyword &amp; Content Gaps</CardTitle>
            </CardHeader>
            <CardContent className="grid gap-4 text-xs md:grid-cols-2 lg:grid-cols-3">
              <div className="rounded-lg bg-slate-50 p-3">
                <p className="font-semibold text-slate-800">Topics Competitors Cover</p>
                <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-600">
                  {liveSeo.content_gaps.competitor_covered_topics.map((x) => (
                    <li key={x}>{x}</li>
                  ))}
                </ul>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <p className="font-semibold text-slate-800">Missing Landing Pages</p>
                <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-600">
                  {liveSeo.content_gaps.missing_landing_pages.map((x) => (
                    <li key={x}>{x}</li>
                  ))}
                </ul>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <p className="font-semibold text-slate-800">Missing Educational Articles</p>
                <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-600">
                  {liveSeo.content_gaps.missing_educational_articles.map((x) => (
                    <li key={x}>{x}</li>
                  ))}
                </ul>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <p className="font-semibold text-slate-800">Long-Tail Opportunities</p>
                <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-600">
                  {liveSeo.content_gaps.long_tail_opportunities.map((x) => (
                    <li key={x}>{x}</li>
                  ))}
                </ul>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <p className="font-semibold text-slate-800">Local Search Opportunities</p>
                <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-600">
                  {liveSeo.content_gaps.local_search_opportunities.map((x) => (
                    <li key={x}>{x}</li>
                  ))}
                </ul>
              </div>
            </CardContent>
          </Card>

          <div className="grid gap-4 md:grid-cols-2">
            {liveSeo.content_topics.map((topic) => (
              <Card key={topic.blog_title}>
                <CardHeader className="pb-2">
                  <div className="flex items-center justify-between gap-2">
                    <Badge variant="info">{topic.target_keyword}</Badge>
                    <span className="text-xs text-slate-500">{topic.suggested_url}</span>
                  </div>
                  <CardTitle className="mt-1 text-base">{topic.blog_title}</CardTitle>
                  <CardDescription>{topic.meta_title}</CardDescription>
                </CardHeader>
                <CardContent className="space-y-2 text-xs text-slate-600">
                  <p>{topic.meta_description}</p>
                  <ul className="list-disc pl-4">
                    {topic.article_outline.map((sec) => (
                      <li key={sec}>{sec}</li>
                    ))}
                  </ul>
                </CardContent>
              </Card>
            ))}
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Prioritized SEO Action Plan</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {liveSeo.action_plan.map((item) => (
                <div
                  key={item.recommendation}
                  className="flex flex-col justify-between gap-2 rounded-lg border border-slate-200 p-3 text-xs sm:flex-row sm:items-center"
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <Badge variant="outline">{item.category}</Badge>
                      <span className="font-semibold text-slate-900">{item.recommendation}</span>
                    </div>
                    <p className="mt-1 text-slate-600">
                      Evidence: {item.evidence_source} • Impact: {item.expected_impact}
                    </p>
                  </div>
                  <Badge variant={item.priority.startsWith("P0") ? "default" : "info"}>
                    {item.priority}
                  </Badge>
                </div>
              ))}
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}
