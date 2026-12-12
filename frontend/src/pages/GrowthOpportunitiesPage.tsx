import { useCallback, useState } from "react";
import { Lightbulb } from "lucide-react";
import { OpportunityPriorityChart } from "@/components/charts/OpportunityPriorityChart";
import { EmptyState } from "@/components/common/EmptyState";
import { PageHeader } from "@/components/common/PageHeader";
import { StrategyToolbar } from "@/components/strategy/StrategyToolbar";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { StrategyBundle } from "@/types/strategy";

export function GrowthOpportunitiesPage() {
  const [liveBundle, setLiveBundle] = useState<StrategyBundle | null>(null);
  const handleLoaded = useCallback((b: StrategyBundle | null) => setLiveBundle(b), []);
  const items = liveBundle?.opportunities;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Growth Opportunities"
        description="Prioritized marketing initiatives ranked by business impact vs. implementation effort."
        provenance="live_api"
      />

      <StrategyToolbar onStrategyLoaded={handleLoaded} />

      {!items || items.length === 0 ? (
        <EmptyState
          icon={Lightbulb}
          title="No Growth Opportunities Generated Yet"
          description="Select your analyzed business above and click Generate AI Strategy."
        />
      ) : (
        <>
          <Card>
            <CardHeader>
              <CardTitle>Impact vs. Effort Prioritization Matrix</CardTitle>
              <CardDescription>Top-left quadrant represents highest-leverage quick wins</CardDescription>
            </CardHeader>
            <CardContent>
              <OpportunityPriorityChart items={items} />
            </CardContent>
          </Card>

          <div className="grid gap-4 md:grid-cols-2">
            {items.map((opp) => (
              <Card key={opp.opportunity_title}>
                <CardHeader className="pb-3">
                  <div className="flex items-start justify-between gap-2">
                    <CardTitle className="text-base">{opp.opportunity_title}</CardTitle>
                    <Badge variant={opp.priority.startsWith("P0") ? "default" : "info"}>
                      {opp.priority}
                    </Badge>
                  </div>
                  <CardDescription>
                    Impact: {opp.business_impact} ({opp.business_impact_score}) • Effort:{" "}
                    {opp.estimated_effort} ({opp.estimated_effort_score})
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-2.5 text-xs">
                  <p className="text-sm text-slate-700">{opp.description}</p>
                  <p className="text-slate-600">
                    <strong>Reasoning:</strong> {opp.reasoning}
                  </p>
                  <div className="rounded-lg border border-indigo-100 bg-indigo-50/50 p-2.5 text-indigo-900">
                    <strong>Next Action:</strong> {opp.recommended_next_action}
                  </div>
                  <p className="text-[11px] text-slate-500">Evidence: {opp.evidence_source}</p>
                </CardContent>
              </Card>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
