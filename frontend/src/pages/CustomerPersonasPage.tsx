import { useCallback, useState } from "react";
import { Users } from "lucide-react";
import { EmptyState } from "@/components/common/EmptyState";
import { PageHeader } from "@/components/common/PageHeader";
import { StrategyToolbar } from "@/components/strategy/StrategyToolbar";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { StrategyBundle } from "@/types/strategy";

export function CustomerPersonasPage() {
  const [liveBundle, setLiveBundle] = useState<StrategyBundle | null>(null);
  const handleLoaded = useCallback((b: StrategyBundle | null) => setLiveBundle(b), []);

  const livePersonas = liveBundle?.personas;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Customer Personas"
        description="AI-generated buyer hypotheses (validate with customer interviews before scaling spend)."
        provenance="live_api"
      />

      <StrategyToolbar onStrategyLoaded={handleLoaded} />

      {livePersonas && livePersonas.length > 0 ? (
        <div className="grid gap-6 lg:grid-cols-2">
          {livePersonas.map((p) => (
            <Card key={p.persona_name}>
              <CardHeader>
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <CardTitle>{p.persona_name}</CardTitle>
                    <CardDescription>
                      {p.occupation} • Age {p.age_range} • {p.location}
                    </CardDescription>
                  </div>
                  <Badge variant="warning">AI Hypothesis</Badge>
                </div>
                <p className="mt-1 text-xs text-slate-500">{p.demographics}</p>
              </CardHeader>
              <CardContent className="space-y-3 text-xs">
                <div className="rounded-lg border border-amber-200 bg-amber-50/60 p-2.5 text-amber-900">
                  {p.hypothesis_note}
                </div>
                <div className="grid gap-3 sm:grid-cols-2">
                  <div className="rounded-lg bg-slate-50 p-3">
                    <p className="font-semibold text-slate-700">Pain Points</p>
                    <ul className="mt-1 list-disc pl-4 text-slate-600">
                      {p.pain_points.map((x) => (
                        <li key={x}>{x}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-lg bg-slate-50 p-3">
                    <p className="font-semibold text-slate-700">Needs &amp; Motivations</p>
                    <ul className="mt-1 list-disc pl-4 text-slate-600">
                      {[...p.needs, ...p.buying_motivations].slice(0, 4).map((x) => (
                        <li key={x}>{x}</li>
                      ))}
                    </ul>
                  </div>
                </div>
                <div className="grid gap-3 sm:grid-cols-2">
                  <div className="rounded-lg bg-slate-50 p-3">
                    <p className="font-semibold text-slate-700">Online Behaviour &amp; Interests</p>
                    <ul className="mt-1 list-disc pl-4 text-slate-600">
                      {[...p.online_behaviour, ...p.interests].slice(0, 4).map((x) => (
                        <li key={x}>{x}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-lg bg-slate-50 p-3">
                    <p className="font-semibold text-slate-700">Decision Factors</p>
                    <ul className="mt-1 list-disc pl-4 text-slate-600">
                      {p.purchase_decision_factors.map((x) => (
                        <li key={x}>{x}</li>
                      ))}
                    </ul>
                  </div>
                </div>
                <div className="rounded-lg border border-indigo-100 bg-indigo-50/50 p-3">
                  <p className="font-semibold text-indigo-900">Suitable Marketing Messages</p>
                  <ul className="mt-1 list-disc pl-4 text-indigo-800">
                    {p.suitable_marketing_messages.map((m) => (
                      <li key={m}>{m}</li>
                    ))}
                  </ul>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {p.preferred_platforms.map((ch) => (
                    <Badge key={ch} variant="outline">
                      {ch}
                    </Badge>
                  ))}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : (
        <EmptyState
          icon={Users}
          title="No Customer Personas Generated Yet"
          description="Select your analyzed business above and click Generate AI Strategy."
        />
      )}
    </div>
  );
}
