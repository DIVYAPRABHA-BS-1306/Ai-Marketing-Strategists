import { useEffect, useState, type FormEvent } from "react";
import { Info, Loader2, Megaphone, Sparkles } from "lucide-react";
import { BudgetAllocationChart } from "@/components/charts/BudgetAllocationChart";
import { EmptyState } from "@/components/common/EmptyState";
import { ErrorBanner } from "@/components/common/ErrorBanner";
import { PageHeader } from "@/components/common/PageHeader";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useWorkspace } from "@/context/WorkspaceContext";
import { fetchCampaignPlan, generateCampaignPlan } from "@/services/campaignService";
import type { CampaignPlanResult } from "@/types/campaigns";

const OBJECTIVES = [
  "Brand awareness",
  "Website traffic",
  "Lead generation",
  "Sales conversion",
  "App downloads",
  "Customer engagement",
];

export function CampaignPlannerPage() {
  const { businesses, activeBusinessId, setActiveBusinessId } = useWorkspace();
  const [selectedObjectives, setSelectedObjectives] = useState<string[]>([
    "Lead generation",
    "Website traffic",
  ]);
  const [totalBudget, setTotalBudget] = useState("5000");
  const [durationDays, setDurationDays] = useState("30");
  const [geography, setGeography] = useState("North America");
  const [useCustomWeights, setUseCustomWeights] = useState(false);
  const [weights, setWeights] = useState<Record<string, number>>({
    Instagram: 25,
    Facebook: 15,
    LinkedIn: 35,
    Google: 25,
  });

  const [livePlan, setLivePlan] = useState<CampaignPlanResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!activeBusinessId) {
      setLivePlan(null);
      return;
    }
    fetchCampaignPlan(activeBusinessId)
      .then(setLivePlan)
      .catch(() => setLivePlan(null));
  }, [activeBusinessId]);

  const toggleObjective = (obj: string) => {
    setSelectedObjectives((prev) =>
      prev.includes(obj) ? prev.filter((x) => x !== obj) : [...prev, obj]
    );
  };

  const handlePlan = async (e: FormEvent) => {
    e.preventDefault();
    if (!activeBusinessId) {
      setError("Analyze a primary business website first on New Business Analysis.");
      return;
    }
    if (selectedObjectives.length === 0) {
      setError("Select at least one marketing objective.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const result = await generateCampaignPlan({
        business_id: activeBusinessId,
        selected_objectives: selectedObjectives,
        total_budget: Number(totalBudget),
        duration_days: Number(durationDays),
        target_geography: geography.trim(),
        currency: "USD",
        custom_platform_weights: useCustomWeights ? weights : null,
      });
      setLivePlan(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Campaign planning failed.");
    } finally {
      setLoading(false);
    }
  };

  const chartCampaigns = livePlan
    ? livePlan.budget_allocations.map((a, idx) => ({
        id: String(idx),
        name: a.platform,
        channel: a.platform,
        funnelStage: "MOFU" as const,
        objective: a.allocation_rationale,
        allocatedBudget: a.allocated_budget,
        budgetSharePct: a.share_pct,
        estimatedRoas: `${livePlan.currency} ${a.daily_spend_estimate}/day`,
        estimatedLeads: "Planning estimate",
        provenance: "estimated_benchmark" as const,
      }))
    : [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Campaign & Budget Planner"
        description="Configurable multi-platform media allocation, scenario modeling, and campaign execution briefs."
        provenance="estimated_benchmark"
      />

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <Megaphone className="h-4 w-4 text-indigo-600" />
            Configure Campaign Parameters
          </CardTitle>
          <CardDescription>
            Select objectives, budget, duration, and geography to generate a tailored plan.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handlePlan} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-4">
              <div className="space-y-1.5">
                <Label>Business</Label>
                <select
                  value={activeBusinessId}
                  onChange={(e) => setActiveBusinessId(e.target.value)}
                  className="h-9 w-full rounded-md border border-input bg-white px-3 text-sm"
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
              </div>
              <div className="space-y-1.5">
                <Label>Total Budget (USD)</Label>
                <Input
                  type="number"
                  min={100}
                  step={100}
                  value={totalBudget}
                  onChange={(e) => setTotalBudget(e.target.value)}
                  required
                />
              </div>
              <div className="space-y-1.5">
                <Label>Duration (Days)</Label>
                <Input
                  type="number"
                  min={7}
                  max={365}
                  value={durationDays}
                  onChange={(e) => setDurationDays(e.target.value)}
                  required
                />
              </div>
              <div className="space-y-1.5">
                <Label>Target Geography</Label>
                <Input
                  value={geography}
                  onChange={(e) => setGeography(e.target.value)}
                  required
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <Label>Campaign Objectives</Label>
              <div className="flex flex-wrap gap-2">
                {OBJECTIVES.map((obj) => {
                  const active = selectedObjectives.includes(obj);
                  return (
                    <button
                      key={obj}
                      type="button"
                      onClick={() => toggleObjective(obj)}
                      className={`rounded-full border px-3 py-1 text-xs font-medium transition-colors cursor-pointer ${
                        active
                          ? "border-indigo-600 bg-indigo-600 text-white"
                          : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                      }`}
                    >
                      {obj}
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="space-y-2 rounded-lg bg-slate-50 p-3">
              <label className="flex cursor-pointer items-center gap-2 text-xs font-medium text-slate-700">
                <input
                  type="checkbox"
                  checked={useCustomWeights}
                  onChange={(e) => setUseCustomWeights(e.target.checked)}
                />
                Override AI-recommended platform budget split
              </label>
              {useCustomWeights && (
                <div className="grid gap-3 pt-2 sm:grid-cols-4">
                  {(["Instagram", "Facebook", "LinkedIn", "Google"] as const).map((plat) => (
                    <div key={plat} className="space-y-1">
                      <Label className="text-xs">{plat} Weight</Label>
                      <Input
                        type="number"
                        min={0}
                        max={100}
                        value={weights[plat]}
                        onChange={(e) =>
                          setWeights((prev) => ({ ...prev, [plat]: Number(e.target.value) }))
                        }
                      />
                    </div>
                  ))}
                </div>
              )}
            </div>

            <Button type="submit" disabled={loading || !activeBusinessId}>
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
              Generate Campaign Plan
            </Button>
          </form>
        </CardContent>
      </Card>

      {error && <ErrorBanner title="Campaign Planner Error" message={error} />}

      {!livePlan ? (
        <EmptyState
          icon={Megaphone}
          title="No Campaign Plan Generated Yet"
          description="Configure your objectives, total budget, duration, and geography above, then click Generate Campaign Plan."
        />
      ) : (
        <>
          <div className="flex items-start gap-2.5 rounded-xl border border-indigo-100 bg-indigo-50/60 p-3.5 text-xs text-indigo-950">
            <Info className="mt-0.5 h-4 w-4 shrink-0 text-indigo-600" />
            <p>{livePlan.disclaimer}</p>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Budget Distribution Across Platforms</CardTitle>
              <CardDescription>
                {livePlan.currency} {livePlan.total_budget.toLocaleString()} over{" "}
                {livePlan.duration_days} days ({livePlan.target_geography})
              </CardDescription>
            </CardHeader>
            <CardContent>
              <BudgetAllocationChart campaigns={chartCampaigns} currency={livePlan.currency} />
            </CardContent>
          </Card>

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {livePlan.budget_allocations.map((alloc) => (
              <Card key={alloc.platform}>
                <CardHeader className="pb-2">
                  <div className="flex items-center justify-between">
                    <CardTitle className="text-base">{alloc.platform}</CardTitle>
                    <Badge variant="info">{alloc.share_pct}%</Badge>
                  </div>
                  <CardDescription>
                    {livePlan.currency} {alloc.allocated_budget.toLocaleString()} •{" "}
                    {livePlan.currency} {alloc.daily_spend_estimate}/day
                  </CardDescription>
                </CardHeader>
                <CardContent className="text-xs text-slate-600">
                  {alloc.allocation_rationale}
                </CardContent>
              </Card>
            ))}
          </div>

          <div className="grid gap-4 md:grid-cols-3">
            {livePlan.budget_scenarios.map((sc) => (
              <Card key={sc.tier}>
                <CardHeader className="pb-2">
                  <div className="flex items-center justify-between">
                    <CardTitle className="text-base">{sc.tier} Budget Scenario</CardTitle>
                    <Badge variant={sc.tier === "Medium" ? "default" : "outline"}>
                      {livePlan.currency} {sc.total_budget.toLocaleString()}
                    </Badge>
                  </div>
                  <CardDescription>
                    Est. {livePlan.currency} {sc.daily_spend_estimate}/day
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-2 text-xs text-slate-600">
                  <p><strong>Focus:</strong> {sc.recommended_focus}</p>
                  <p><strong>Outlook:</strong> {sc.directional_kpi_outlook}</p>
                </CardContent>
              </Card>
            ))}
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            {livePlan.campaigns.map((cmp) => (
              <Card key={cmp.campaign_name}>
                <CardHeader className="pb-2">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <CardTitle className="text-base">{cmp.campaign_name}</CardTitle>
                      <CardDescription>
                        {cmp.platform} • {cmp.objective} • {cmp.duration_days} days
                      </CardDescription>
                    </div>
                    <Badge variant="info">
                      {livePlan.currency} {cmp.recommended_budget.toLocaleString()}
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent className="space-y-2.5 text-xs text-slate-700">
                  <p><strong>Audience:</strong> {cmp.target_audience} ({cmp.audience_segment})</p>
                  <p><strong>Message:</strong> {cmp.campaign_message}</p>
                  <p><strong>Creative:</strong> {cmp.creative_concept}</p>
                  <p><strong>CTA:</strong> {cmp.cta}</p>
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {cmp.success_kpis.map((k) => (
                      <Badge key={k} variant="outline">{k}</Badge>
                    ))}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Campaign Timeline</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3 text-xs">
                {livePlan.campaign_timeline.map((ph) => (
                  <div key={ph.phase} className="rounded-lg bg-slate-50 p-3">
                    <p className="font-semibold text-slate-900">{ph.phase} — {ph.focus}</p>
                    <ul className="mt-1 list-disc pl-4 text-slate-600">
                      {ph.key_actions.map((a) => (
                        <li key={a}>{a}</li>
                      ))}
                    </ul>
                  </div>
                ))}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Expected KPI Framework &amp; Assumptions</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3 text-xs">
                {livePlan.expected_kpi_framework.map((kf) => (
                  <div key={kf.funnel_stage} className="rounded-lg border border-slate-100 p-3">
                    <p className="font-semibold text-indigo-800">{kf.funnel_stage}</p>
                    <p className="mt-0.5 text-slate-700">{kf.primary_metrics.join(" • ")}</p>
                    <p className="mt-0.5 text-slate-500">{kf.measurement_note}</p>
                  </div>
                ))}
                <div className="rounded-lg bg-slate-50 p-3">
                  <p className="font-semibold text-slate-800">Allocation Assumptions</p>
                  <ul className="mt-1 list-disc pl-4 text-slate-600">
                    {livePlan.allocation_assumptions.map((a) => (
                      <li key={a}>{a}</li>
                    ))}
                  </ul>
                </div>
              </CardContent>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
