import { useCallback, useState } from "react";
import { Compass, Sparkles } from "lucide-react";
import { EmptyState } from "@/components/common/EmptyState";
import { PageHeader } from "@/components/common/PageHeader";
import { StrategyToolbar } from "@/components/strategy/StrategyToolbar";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { StrategyBundle } from "@/types/strategy";

export function BrandStrategyPage() {
  const [liveBundle, setLiveBundle] = useState<StrategyBundle | null>(null);
  const handleLoaded = useCallback((b: StrategyBundle | null) => setLiveBundle(b), []);

  const bi = liveBundle?.brand_intelligence;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Brand Intelligence & Positioning"
        description="Evidence-backed positioning, USP, value proposition, brand personality, and differentiation strategy."
        provenance="live_api"
      />

      <StrategyToolbar onStrategyLoaded={handleLoaded} />

      {bi ? (
        <div className="space-y-6">
          <Card className="border-indigo-200 bg-gradient-to-br from-white to-indigo-50/40">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-indigo-600" />
                Core Value Proposition &amp; USP
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="rounded-xl border border-slate-200 bg-white p-4">
                <p className="text-xs font-semibold uppercase text-slate-500">
                  Core Value Proposition
                </p>
                <p className="mt-1 text-base font-medium text-slate-900">
                  {bi.core_value_proposition}
                </p>
              </div>
              <div className="rounded-xl border border-slate-200 bg-white p-4">
                <p className="text-xs font-semibold uppercase text-slate-500">
                  Unique Selling Proposition (USP)
                </p>
                <p className="mt-1 text-sm text-slate-800">{bi.unique_selling_proposition}</p>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs font-semibold text-slate-600">Brand Personality:</span>
                {bi.brand_personality.map((trait) => (
                  <Badge key={trait} variant="info">
                    {trait}
                  </Badge>
                ))}
              </div>
            </CardContent>
          </Card>

          <div className="grid gap-6 md:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Brand Positioning &amp; Messaging</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3 text-sm text-slate-700">
                <p>{bi.brand_positioning}</p>
                <p className="rounded-lg bg-slate-50 p-3 text-xs text-slate-700">
                  <strong>Messaging:</strong> {bi.brand_messaging}
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Differentiation Strategy &amp; Evidence</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3 text-sm text-slate-700">
                <p>{bi.differentiation_strategy}</p>
                {bi.evidence_citations.length > 0 && (
                  <div className="rounded-lg bg-slate-50 p-3 text-xs">
                    <p className="font-semibold text-slate-700">Evidence Citations</p>
                    <ul className="mt-1 list-disc space-y-1 pl-4 text-slate-600">
                      {bi.evidence_citations.map((ev) => (
                        <li key={ev}>{ev}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </div>
      ) : (
        <EmptyState
          icon={Compass}
          title="No Brand Strategy Generated Yet"
          description="Select your analyzed business above and click Generate AI Strategy to synthesize brand positioning, SWOT, personas, and platform playbooks."
        />
      )}
    </div>
  );
}
