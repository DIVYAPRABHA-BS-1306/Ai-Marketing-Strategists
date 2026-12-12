import type { ReactNode } from "react";
import { ProvenanceBadge } from "@/components/common/ProvenanceBadge";
import type { ProvenanceType } from "@/types/dashboard";

interface PageHeaderProps {
  title: string;
  description: string;
  provenance?: ProvenanceType;
  actions?: ReactNode;
}

export function PageHeader({
  title,
  description,
  provenance = "demo_data",
  actions,
}: PageHeaderProps) {
  return (
    <div className="flex flex-col justify-between gap-4 border-b border-slate-200/80 pb-5 sm:flex-row sm:items-center">
      <div className="space-y-1">
        <div className="flex flex-wrap items-center gap-2.5">
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">{title}</h1>
          <ProvenanceBadge type={provenance} />
        </div>
        <p className="text-sm text-slate-600">{description}</p>
      </div>
      {actions && <div className="flex shrink-0 items-center gap-2">{actions}</div>}
    </div>
  );
}
