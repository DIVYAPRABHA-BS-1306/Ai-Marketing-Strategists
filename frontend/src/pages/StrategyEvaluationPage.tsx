import { useEffect, useState, type FormEvent } from "react";
import { AlertTriangle, Award, CheckCircle2, Info, Loader2, RefreshCw, Sparkles } from "lucide-react";
import { EvaluationRadarChart } from "@/components/charts/EvaluationRadarChart";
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
  evaluateStrategy,
  fetchLatestEvaluation,
  optimizeAndReevaluate,
} from "@/services/evaluationService";
import type { StrategyEvaluationResult } from "@/types/evaluation";

export function StrategyEvaluationPage() {
  const { businesses, activeBusinessId, setActiveBusinessId } = useWorkspace();
  const [liveEval, setLiveEval] = useState<StrategyEvaluationResult | null>(null);
  const [revisionNote, setRevisionNote] = useState("");
  const [busyAction, setBusyAction] = useState<"evaluate" | "optimize" | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!activeBusinessId) {
      setLiveEval(null);
      return;
    }
    fetchLatestEvaluation(activeBusinessId)
      .then(setLiveEval)
      .catch(() => setLiveEval(null));
  }, [activeBusinessId]);

  const handleEvaluate = async () => {
    if (!activeBusinessId) {
      setError("Analyze a business and generate a strategy first.");
      return;
    }
    setError(null);
    setBusyAction("evaluate");
    try {
      const res = await evaluateStrategy(activeBusinessId);
      setLiveEval(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Evaluation failed.");
    } finally {
      setBusyAction(null);
    }
  };

  const handleOptimize = async (e: FormEvent) => {
    e.preventDefault();
    if (!activeBusinessId) return;
    setError(null);
    setBusyAction("optimize");
    try {
      const res = await optimizeAndReevaluate(activeBusinessId, revisionNote.trim());
      setLiveEval(res);
      setRevisionNote("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Strategy revision failed.");
    } finally {
      setBusyAction(null);
    }
  };

  const radarData = liveEval
    ? liveEval.criteria.map((c) => ({
        dimension: c.criterion,
        score: c.pct,
        fullMark: 100,
      }))
    : [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Strategy Evaluation & Improvement Loop"
        description="Deterministic 100-point rubric scoring + AI qualitative audit and iterative optimization."
        provenance="live_api"
        actions={
          <Button onClick={() => void handleEvaluate()} disabled={busyAction !== null || !activeBusinessId}>
            {busyAction === "evaluate" ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Award className="h-4 w-4" />
            )}
            Evaluate Strategy
          </Button>
        }
      />

      <Card>
        <CardContent className="space-y-3 p-4">
          <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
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
            <form onSubmit={handleOptimize} className="flex flex-1 gap-2">
              <Input
                value={revisionNote}
                onChange={(e) => setRevisionNote(e.target.value)}
                placeholder="Optional revision focus (e.g. strengthen differentiation & BOFU CTAs)..."
                disabled={busyAction !== null || !activeBusinessId}
              />
              <Button
                type="submit"
                variant="outline"
                disabled={busyAction !== null || !activeBusinessId}
                className="shrink-0"
              >
                {busyAction === "optimize" ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <RefreshCw className="h-4 w-4" />
                )}
                Revise &amp; Re-Evaluate
              </Button>
            </form>
          </div>
          {error && <ErrorBanner title="Evaluation Notice" message={error} />}
        </CardContent>
      </Card>

      {!liveEval ? (
        <EmptyState
          icon={Award}
          title="Strategy Not Evaluated Yet"
          description="Generate a marketing strategy for this business, then click Evaluate Strategy above to run the 100-point rubric."
        />
      ) : (
        <>
          <div className="flex items-start gap-2.5 rounded-xl border border-indigo-100 bg-indigo-50/60 p-3.5 text-xs text-indigo-950">
            <Info className="mt-0.5 h-4 w-4 shrink-0 text-indigo-600" />
            <p>{liveEval.disclaimer}</p>
          </div>

          <div className="grid gap-6 lg:grid-cols-3">
            <Card className="flex flex-col justify-between bg-gradient-to-br from-slate-900 to-indigo-950 text-white">
              <CardHeader>
                <CardDescription className="text-indigo-200">100-Point Rubric Score</CardDescription>
                <CardTitle className="text-4xl font-bold text-white">
                  {liveEval.overall_score} / 100
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <p className="text-sm leading-relaxed text-indigo-100">{liveEval.summary}</p>
                {liveEval.before_after && (
                  <div className="rounded-lg bg-white/10 p-3 text-xs">
                    <p className="font-semibold text-white">Before vs. After Revision</p>
                    <p className="mt-1 text-indigo-100">
                      {liveEval.before_after.before_overall_score} →{" "}
                      <strong>{liveEval.before_after.after_overall_score}</strong> (
                      {liveEval.before_after.overall_delta >= 0 ? "+" : ""}
                      {liveEval.before_after.overall_delta} pts)
                    </p>
                  </div>
                )}
              </CardContent>
            </Card>

            <Card className="lg:col-span-2">
              <CardHeader>
                <CardTitle>8-Criteria Strategy Rubric (% of Max Points)</CardTitle>
                <CardDescription>
                  Audience (20), Positioning (15), Competitor Diff (15), Content (15), SEO (10),
                  Platforms (10), Budget (10), KPIs (5)
                </CardDescription>
              </CardHeader>
              <CardContent>
                <EvaluationRadarChart data={radarData} />
              </CardContent>
            </Card>
          </div>

          {liveEval.before_after && (
            <Card className="border-indigo-200">
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-base">
                  <Sparkles className="h-4 w-4 text-indigo-600" />
                  Before &amp; After Revision Comparison
                </CardTitle>
              </CardHeader>
              <CardContent className="overflow-x-auto">
                <table className="w-full min-w-[540px] text-left text-xs">
                  <thead>
                    <tr className="border-b border-slate-200 uppercase text-slate-500">
                      <th className="py-2 pr-3">Criterion</th>
                      <th className="py-2 pr-3">Before</th>
                      <th className="py-2 pr-3">After</th>
                      <th className="py-2">Delta</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {liveEval.before_after.criterion_deltas.map((row) => (
                      <tr key={row.criterion}>
                        <td className="py-2 pr-3 font-medium text-slate-900">{row.criterion}</td>
                        <td className="py-2 pr-3">{row.before_score}/{row.max_score}</td>
                        <td className="py-2 pr-3 font-semibold">{row.after_score}/{row.max_score}</td>
                        <td className="py-2">
                          <Badge variant={row.delta > 0 ? "success" : row.delta < 0 ? "warning" : "secondary"}>
                            {row.delta >= 0 ? `+${row.delta}` : row.delta}
                          </Badge>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </CardContent>
            </Card>
          )}

          <div className="grid gap-4 md:grid-cols-2">
            {liveEval.criteria.map((c) => (
              <Card key={c.criterion}>
                <CardHeader className="pb-2">
                  <div className="flex items-center justify-between gap-2">
                    <CardTitle className="text-base">{c.criterion}</CardTitle>
                    <Badge variant={c.pct >= 80 ? "success" : c.pct >= 55 ? "info" : "warning"}>
                      {c.score} / {c.max_score} ({c.pct}%)
                    </Badge>
                  </div>
                  <Progress value={c.pct} className="mt-2" />
                </CardHeader>
                <CardContent className="space-y-2 text-xs">
                  <p className="text-slate-700">{c.reason}</p>
                  {c.weaknesses.length > 0 && (
                    <div className="rounded-lg bg-amber-50/70 p-2.5 text-amber-900">
                      <strong>Weaknesses:</strong> {c.weaknesses.join("; ")}
                    </div>
                  )}
                  {c.improvements.length > 0 && (
                    <div className="rounded-lg bg-indigo-50/60 p-2.5 text-indigo-900">
                      <strong>Improvements:</strong> {c.improvements.join("; ")}
                    </div>
                  )}
                </CardContent>
              </Card>
            ))}
          </div>

          <div className="grid gap-6 lg:grid-cols-3">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-base">
                  <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                  Strategy Strengths
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-2 text-xs">
                {liveEval.strategy_strengths.map((s) => (
                  <div key={s} className="rounded-lg bg-emerald-50/70 p-2.5 text-emerald-900">{s}</div>
                ))}
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-base">
                  <AlertTriangle className="h-4 w-4 text-amber-600" />
                  Missing Elements &amp; Risks
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-2 text-xs">
                {[...liveEval.missing_elements, ...liveEval.risk_analysis].map((item) => (
                  <div key={item} className="rounded-lg bg-amber-50/70 p-2.5 text-amber-900">{item}</div>
                ))}
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Priority Action List</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2 text-xs">
                {liveEval.priority_action_list.map((act) => (
                  <div key={act} className="rounded-lg bg-slate-50 p-2.5 text-slate-800">{act}</div>
                ))}
              </CardContent>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
