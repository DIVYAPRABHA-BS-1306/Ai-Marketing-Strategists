import { useCallback, useState } from "react";
import { Grid2X2 } from "lucide-react";
import { EmptyState } from "@/components/common/EmptyState";
import { PageHeader } from "@/components/common/PageHeader";
import { StrategyToolbar } from "@/components/strategy/StrategyToolbar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { StrategyBundle, SwotItem } from "@/types/strategy";

function Quadrant({
  title,
  items,
  tone,
}: {
  title: string;
  items: SwotItem[];
  tone: string;
}) {
  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className={tone}>{title}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        {items.map((item) => (
          <div key={item.point} className="rounded-lg border border-slate-100 bg-slate-50/80 p-3 text-xs">
            <p className="font-semibold text-slate-900">{item.point}</p>
            <p className="mt-1 text-slate-600">{item.strategic_implication}</p>
            <p className="mt-1 text-[11px] text-indigo-700">Evidence: {item.evidence_source}</p>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}

export function SwotAnalysisPage() {
  const [liveBundle, setLiveBundle] = useState<StrategyBundle | null>(null);
  const handleLoaded = useCallback((b: StrategyBundle | null) => setLiveBundle(b), []);
  const swot = liveBundle?.swot_analysis;

  return (
    <div className="space-y-6">
      <PageHeader
        title="SWOT Analysis"
        description="Evidence-linked Strengths, Weaknesses, Opportunities, and Threats."
        provenance="live_api"
      />

      <StrategyToolbar onStrategyLoaded={handleLoaded} />

      {!swot ? (
        <EmptyState
          icon={Grid2X2}
          title="No SWOT Analysis Generated Yet"
          description="Select your analyzed business above and click Generate AI Strategy."
        />
      ) : (
        <div className="grid gap-6 md:grid-cols-2">
          <Quadrant title="Strengths" items={swot.strengths} tone="text-emerald-800" />
          <Quadrant title="Weaknesses" items={swot.weaknesses} tone="text-amber-800" />
          <Quadrant title="Opportunities" items={swot.opportunities} tone="text-indigo-800" />
          <Quadrant title="Threats" items={swot.threats} tone="text-rose-800" />
        </div>
      )}
    </div>
  );
}
