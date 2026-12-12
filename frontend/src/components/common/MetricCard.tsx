import type { LucideIcon } from "lucide-react";
import { Info } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Tooltip } from "@/components/ui/tooltip";

interface MetricCardProps {
  title: string;
  value: string | number;
  subtitle: string;
  icon: LucideIcon;
  tooltip?: string;
  accent?: string;
}

export function MetricCard({
  title,
  value,
  subtitle,
  icon: Icon,
  tooltip,
  accent = "text-indigo-600 bg-indigo-50",
}: MetricCardProps) {
  return (
    <Card className="transition-shadow hover:shadow-md">
      <CardContent className="p-5">
        <div className="flex items-start justify-between gap-2">
          <div className="space-y-1">
            <div className="flex items-center gap-1.5 text-xs font-medium text-slate-500">
              <span>{title}</span>
              {tooltip && (
                <Tooltip content={tooltip}>
                  <Info className="h-3.5 w-3.5 cursor-help text-slate-400" />
                </Tooltip>
              )}
            </div>
            <p className="text-2xl font-bold tracking-tight text-slate-900">{value}</p>
            <p className="text-xs text-slate-500">{subtitle}</p>
          </div>
          <div className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl ${accent}`}>
            <Icon className="h-5 w-5" />
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
