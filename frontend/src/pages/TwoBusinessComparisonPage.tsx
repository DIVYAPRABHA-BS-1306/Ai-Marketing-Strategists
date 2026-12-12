import { useState, type FormEvent } from "react";
import { GitCompare, Loader2, Sparkles, Swords } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { ErrorBanner } from "@/components/common/ErrorBanner";
import { PageHeader } from "@/components/common/PageHeader";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  compareTwoBusinesses,
  generateDifferentiatedStrategy,
} from "@/services/competitiveIntelligenceService";
import type {
  DifferentiatedStrategyResult,
  DualCompareResult,
} from "@/types/competitiveIntelligence";

export function TwoBusinessComparisonPage() {
  const [urlA, setUrlA] = useState("https://");
  const [urlB, setUrlB] = useState("https://");
  const [industry, setIndustry] = useState("");
  const [targetMarket, setTargetMarket] = useState("North America");

  const [comparison, setComparison] = useState<DualCompareResult | null>(null);
  const [selectedBiz, setSelectedBiz] = useState<"business_a" | "business_b">("business_a");
  const [diffStrategy, setDiffStrategy] = useState<DifferentiatedStrategyResult | null>(null);

  const [loadingCompare, setLoadingCompare] = useState(false);
  const [loadingStrategy, setLoadingStrategy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleCompare = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setDiffStrategy(null);
    setLoadingCompare(true);
    try {
      const res = await compareTwoBusinesses({
        business_a_url: urlA.trim(),
        business_b_url: urlB.trim(),
        industry: industry.trim(),
        target_market: targetMarket.trim(),
      });
      setComparison(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Two-business comparison failed.");
    } finally {
      setLoadingCompare(false);
    }
  };

  const handleGenerateDifferentiated = async () => {
    if (!comparison) return;
    setError(null);
    setLoadingStrategy(true);
    try {
      const res = await generateDifferentiatedStrategy({
        selected_business: selectedBiz,
        comparison_context: comparison,
      });
      setDiffStrategy(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Differentiated strategy generation failed.");
    } finally {
      setLoadingStrategy(false);
    }
  };

  const overlapChartData = comparison
    ? [
        { segment: `${comparison.business_a.business_name} Unique`, pct: comparison.audience_overlap.business_a_unique_pct },
        { segment: "Shared Audience", pct: comparison.audience_overlap.shared_pct },
        { segment: `${comparison.business_b.business_name} Unique`, pct: comparison.audience_overlap.business_b_unique_pct },
      ]
    : [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Two-Business Competitive Comparison"
        description="Compare two competing public business websites side by side and generate a differentiated marketing strategy."
        provenance="live_api"
      />

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <GitCompare className="h-4 w-4 text-indigo-600" />
            Compare Business A vs. Business B
          </CardTitle>
          <CardDescription>
            Both websites are scraped independently while keeping verified facts separate from AI inferences.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleCompare} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label>Business A Website URL</Label>
                <Input type="url" value={urlA} onChange={(e) => setUrlA(e.target.value)} required />
              </div>
              <div className="space-y-1.5">
                <Label>Business B Website URL</Label>
                <Input type="url" value={urlB} onChange={(e) => setUrlB(e.target.value)} required />
              </div>
              <div className="space-y-1.5">
                <Label>Industry</Label>
                <Input value={industry} onChange={(e) => setIndustry(e.target.value)} placeholder="e.g. B2B Project Management" required />
              </div>
              <div className="space-y-1.5">
                <Label>Target Market</Label>
                <Input value={targetMarket} onChange={(e) => setTargetMarket(e.target.value)} required />
              </div>
            </div>
            <Button type="submit" disabled={loadingCompare}>
              {loadingCompare ? <Loader2 className="h-4 w-4 animate-spin" /> : <Swords className="h-4 w-4" />}
              Run Two-Business Comparison
            </Button>
          </form>
        </CardContent>
      </Card>

      {error && <ErrorBanner title="Competitive Comparison Error" message={error} />}

      {comparison && (
        <div className="space-y-6">
          {/* Side-by-Side Business Profiles */}
          <div className="grid gap-6 lg:grid-cols-2">
            {[comparison.business_a, comparison.business_b].map((biz) => (
              <Card key={biz.label}>
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <CardTitle>{biz.business_name}</CardTitle>
                    <Badge variant="info">{biz.label}</Badge>
                  </div>
                  <CardDescription>{biz.verified_facts.source_url}</CardDescription>
                </CardHeader>
                <CardContent className="space-y-3 text-xs">
                  <div className="rounded-lg bg-slate-50 p-3">
                    <p className="font-semibold text-slate-700">Verified Crawl Facts</p>
                    <p className="mt-1 text-slate-600">Title: {biz.verified_facts.page_title}</p>
                    <p className="text-slate-600">Pricing: {biz.verified_facts.pricing_info}</p>
                  </div>
                  <p className="text-sm text-slate-800">{biz.value_proposition}</p>
                  <div className="flex flex-wrap gap-1.5">
                    {biz.usps.map((u) => (
                      <Badge key={u} variant="outline">{u}</Badge>
                    ))}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Positioning Comparison Matrix */}
          <Card>
            <CardHeader>
              <CardTitle>Positioning Comparison Matrix</CardTitle>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              <table className="w-full min-w-[680px] text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 uppercase text-slate-500">
                    <th className="py-2 pr-4">Dimension</th>
                    <th className="py-2 pr-4">{comparison.business_a.business_name}</th>
                    <th className="py-2 pr-4">{comparison.business_b.business_name}</th>
                    <th className="py-2">Key Difference</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {comparison.positioning_comparison.matrix.map((row) => (
                    <tr key={row.dimension}>
                      <td className="py-2.5 pr-4 font-semibold text-slate-900">{row.dimension}</td>
                      <td className="py-2.5 pr-4 text-slate-700">{row.business_a}</td>
                      <td className="py-2.5 pr-4 text-slate-700">{row.business_b}</td>
                      <td className="py-2.5 text-indigo-800">{row.key_difference}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>

          {/* Content & SEO Gap Analysis */}
          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Content Gap Analysis</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3 text-xs">
                <p><strong>{comparison.business_a.business_name} Themes:</strong> {comparison.content_gaps.business_a_themes.join(", ")}</p>
                <p><strong>{comparison.business_b.business_name} Themes:</strong> {comparison.content_gaps.business_b_themes.join(", ")}</p>
                <p><strong>Missing Topics:</strong> {comparison.content_gaps.missing_topics.join(", ")}</p>
                <p className="text-indigo-800"><strong>Untapped Content:</strong> {comparison.content_gaps.untapped_content_opportunities.join(", ")}</p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle>SEO Gap Analysis</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3 text-xs">
                <p><strong>Shared Keywords:</strong> {comparison.seo_gaps.shared_keyword_opportunities.join(", ")}</p>
                <p><strong>Missing Clusters:</strong> {comparison.seo_gaps.missing_keyword_clusters.join(", ")}</p>
                <p><strong>Missing Landing Pages:</strong> {comparison.seo_gaps.missing_landing_pages.join(", ")}</p>
                <p className="text-indigo-800"><strong>Topic Opportunities:</strong> {comparison.seo_gaps.content_topic_opportunities.join(", ")}</p>
              </CardContent>
            </Card>
          </div>

          {/* Audience Overlap Visualization */}
          <Card>
            <CardHeader>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <CardTitle>Audience Overlap Visualization</CardTitle>
                  <CardDescription>{comparison.audience_overlap.hypothesis_disclaimer}</CardDescription>
                </div>
                <Badge variant="warning">AI Hypothesis</Badge>
              </div>
            </CardHeader>
            <CardContent className="grid gap-6 lg:grid-cols-2">
              <div className="h-56 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={overlapChartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                    <XAxis dataKey="segment" tick={{ fontSize: 11 }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="pct" name="Audience Share %" fill="#4f46e5" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <div className="space-y-2 text-xs">
                <p><strong>Shared Segments:</strong> {comparison.audience_overlap.shared_audience_segments.join(", ")}</p>
                <p><strong>Underserved Audiences:</strong> {comparison.audience_overlap.underserved_audiences.join(", ")}</p>
                <p><strong>Different Motivations:</strong> {comparison.audience_overlap.different_purchasing_motivations.join("; ")}</p>
              </div>
            </CardContent>
          </Card>

          {/* Untapped Opportunities */}
          <div className="grid gap-4 md:grid-cols-3">
            {comparison.untapped_opportunities.map((opp) => (
              <Card key={opp.title}>
                <CardHeader className="pb-2">
                  <CardTitle className="text-base">{opp.title}</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2 text-xs text-slate-700">
                  <p>{opp.description}</p>
                  <p className="text-slate-500"><strong>Why Untapped:</strong> {opp.why_neither_addresses}</p>
                  <p className="text-indigo-800"><strong>Angle:</strong> {opp.recommended_angle}</p>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Differentiated Strategy Generator */}
          <Card className="border-indigo-200 bg-indigo-50/30">
            <CardHeader>
              <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
                <div>
                  <CardTitle>Generate Differentiated Marketing Strategy</CardTitle>
                  <CardDescription>
                    Select which business to build an original, non-derivative growth strategy for.
                  </CardDescription>
                </div>
                <div className="flex items-center gap-2">
                  <select
                    value={selectedBiz}
                    onChange={(e) => setSelectedBiz(e.target.value as "business_a" | "business_b")}
                    className="h-9 rounded-md border border-input bg-white px-3 text-sm"
                  >
                    <option value="business_a">{comparison.business_a.business_name}</option>
                    <option value="business_b">{comparison.business_b.business_name}</option>
                  </select>
                  <Button onClick={() => void handleGenerateDifferentiated()} disabled={loadingStrategy}>
                    {loadingStrategy ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
                    Generate Strategy
                  </Button>
                </div>
              </div>
            </CardHeader>
            {diffStrategy && (
              <CardContent className="space-y-4 text-xs">
                <div className="rounded-lg bg-white p-4">
                  <p className="font-semibold text-slate-900">Unique Positioning for {diffStrategy.target_business_name}</p>
                  <p className="mt-1 text-sm text-slate-800">{diffStrategy.unique_positioning}</p>
                </div>
                <div className="grid gap-4 md:grid-cols-2">
                  <div className="rounded-lg bg-white p-3">
                    <p className="font-semibold text-slate-800">Original Content Themes</p>
                    <ul className="mt-1 list-disc pl-4 text-slate-600">
                      {diffStrategy.original_content_themes.map((t) => (
                        <li key={t}>{t}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-lg bg-white p-3">
                    <p className="font-semibold text-slate-800">New SEO Opportunities</p>
                    <ul className="mt-1 list-disc pl-4 text-slate-600">
                      {diffStrategy.new_seo_opportunities.map((s) => (
                        <li key={s}>{s}</li>
                      ))}
                    </ul>
                  </div>
                </div>
                <div className="grid gap-3 md:grid-cols-2">
                  {diffStrategy.differentiated_campaigns.map((c) => (
                    <div key={c.campaign_name} className="rounded-lg bg-white p-3">
                      <p className="font-semibold text-indigo-900">{c.campaign_name} ({c.platform})</p>
                      <p className="mt-0.5 text-slate-700">{c.core_angle}</p>
                      <p className="mt-0.5 text-slate-500">Segment: {c.target_segment} • CTA: {c.cta}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            )}
          </Card>
        </div>
      )}
    </div>
  );
}
