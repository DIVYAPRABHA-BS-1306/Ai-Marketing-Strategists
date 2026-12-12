import { useEffect, useState } from "react";
import { Loader2, Sparkles } from "lucide-react";
import { ErrorBanner } from "@/components/common/ErrorBanner";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { useWorkspace } from "@/context/WorkspaceContext";
import { fetchLatestStrategy, generateStrategy } from "@/services/strategyService";
import type { StrategyBundle } from "@/types/strategy";

interface StrategyToolbarProps {
  onStrategyLoaded: (bundle: StrategyBundle | null) => void;
}

export function StrategyToolbar({ onStrategyLoaded }: StrategyToolbarProps) {
  const { businesses, activeBusinessId, setActiveBusinessId } = useWorkspace();
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!activeBusinessId) {
      onStrategyLoaded(null);
      return;
    }
    fetchLatestStrategy(activeBusinessId)
      .then(onStrategyLoaded)
      .catch(() => onStrategyLoaded(null));
  }, [activeBusinessId, onStrategyLoaded]);

  const handleGenerate = async () => {
    if (!activeBusinessId) {
      setError("Analyze a business website first on New Business Analysis.");
      return;
    }
    setError(null);
    setGenerating(true);
    try {
      const bundle = await generateStrategy(activeBusinessId);
      onStrategyLoaded(bundle);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Strategy generation failed.");
    } finally {
      setGenerating(false);
    }
  };

  return (
    <Card className="border-slate-200 bg-white">
      <CardContent className="space-y-3 p-4">
        <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
          <div className="flex flex-1 items-center gap-3">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Target Business
            </span>
            <select
              value={activeBusinessId}
              onChange={(e) => setActiveBusinessId(e.target.value)}
              className="h-9 flex-1 rounded-md border border-input bg-white px-3 text-sm sm:max-w-xs"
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
          <Button onClick={() => void handleGenerate()} disabled={generating || !activeBusinessId}>
            {generating ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Synthesizing Strategy...
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" />
                Generate AI Strategy
              </>
            )}
          </Button>
        </div>
        {error && <ErrorBanner title="Strategy Engine Notice" message={error} />}
      </CardContent>
    </Card>
  );
}
