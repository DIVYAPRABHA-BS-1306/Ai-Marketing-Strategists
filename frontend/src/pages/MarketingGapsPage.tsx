import { useCallback, useState } from "react";
import { Target } from "lucide-react";
import { EmptyState } from "@/components/common/EmptyState";
import { PageHeader } from "@/components/common/PageHeader";
import { StrategyToolbar } from "@/components/strategy/StrategyToolbar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { GapItem, StrategyBundle } from "@/types/strategy";

function GapSection({ title, items }: { title: string; items: GapItem[] }) {
  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-base">{title}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        {items.map((item) => (
          <div key={item.gap} className="rounded-lg border border-slate-100 bg-slate-50 p-3 text-xs">
            <p className="font-semibold text-slate-900">{item.gap}</p>
            <p className="mt-1 text-indigo-800">Fix: {item.recommended_fix}</p>
            <p className="mt-1 text-[11px] text-slate-500">Evidence: {item.evidence_source}</p>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}

export function MarketingGapsPage() {
  const [liveBundle, setLiveBundle] = useState<StrategyBundle | null>(null);
  const handleLoaded = useCallback((b: StrategyBundle | null) => setLiveBundle(b), []);
  const gaps = liveBundle?.marketing_gaps;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Marketing Gap Analysis"
        description="Channel, messaging, content, SEO, engagement, and conversion gaps tied to extracted evidence."
        provenance="live_api"
      />

      <StrategyToolbar onStrategyLoaded={handleLoaded} />

      {!gaps ? (
        <EmptyState
          icon={Target}
          title="No Marketing Gaps Generated Yet"
          description="Select your analyzed business above and click Generate AI Strategy."
        />
      ) : (
        <div className="grid gap-6 md:grid-cols-2">
          <GapSection title="Missing Marketing Channels" items={gaps.missing_marketing_channels} />
          <GapSection title="Weak Brand Messaging" items={gaps.weak_brand_messaging} />
          <GapSection title="Content Gaps" items={gaps.content_gaps} />
          <GapSection title="SEO Gaps" items={gaps.seo_gaps} />
          <GapSection
            title="Audience Engagement Opportunities"
            items={gaps.audience_engagement_opportunities}
          />
          <GapSection
            title="Conversion Improvement Opportunities"
            items={gaps.conversion_improvement_opportunities}
          />
        </div>
      )}
    </div>
  );
}
