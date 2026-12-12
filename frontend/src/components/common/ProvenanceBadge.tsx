import { Badge } from "@/components/ui/badge";
import { Tooltip } from "@/components/ui/tooltip";
import type { ProvenanceType } from "@/types/dashboard";

const PROVENANCE_CONFIG: Record<
  ProvenanceType,
  { label: string; variant: "info" | "warning" | "success"; tooltip: string }
> = {
  demo_data: {
    label: "Demo Data",
    variant: "warning",
    tooltip: "Illustrative sample dataset displayed until live backend analysis is connected.",
  },
  estimated_benchmark: {
    label: "Estimated Benchmark",
    variant: "info",
    tooltip: "Modeled projection for planning purposes; not live ad-platform telemetry.",
  },
  live_api: {
    label: "Live API",
    variant: "success",
    tooltip: "Retrieved directly from the FastAPI backend.",
  },
};

export function ProvenanceBadge({ type }: { type: ProvenanceType }) {
  const cfg = PROVENANCE_CONFIG[type];
  return (
    <Tooltip content={cfg.tooltip}>
      <Badge variant={cfg.variant} className="cursor-help">
        {cfg.label}
      </Badge>
    </Tooltip>
  );
}
