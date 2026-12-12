import { useCallback, useState } from "react";
import { Share2 } from "lucide-react";
import { PlatformDistributionChart } from "@/components/charts/PlatformDistributionChart";
import { EmptyState } from "@/components/common/EmptyState";
import { PageHeader } from "@/components/common/PageHeader";
import { StrategyToolbar } from "@/components/strategy/StrategyToolbar";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { PlatformCommonFields, StrategyBundle } from "@/types/strategy";

type PlatformKey = "instagram" | "facebook" | "linkedin" | "google";

const TABS: { key: PlatformKey; label: string }[] = [
  { key: "instagram", label: "Instagram" },
  { key: "facebook", label: "Facebook" },
  { key: "linkedin", label: "LinkedIn" },
  { key: "google", label: "Google" },
];

export function SocialMediaStrategyPage() {
  const [liveBundle, setLiveBundle] = useState<StrategyBundle | null>(null);
  const [activeTab, setActiveTab] = useState<PlatformKey>("instagram");
  const handleLoaded = useCallback((b: StrategyBundle | null) => setLiveBundle(b), []);

  const strategies = liveBundle?.platform_strategies;

  if (!strategies) {
    return (
      <div className="space-y-6">
        <PageHeader
          title="Multi-Platform Marketing Strategy"
          description="Differentiated channel strategies for Instagram, Facebook, LinkedIn, and Google."
          provenance="live_api"
        />
        <StrategyToolbar onStrategyLoaded={handleLoaded} />
        <EmptyState
          icon={Share2}
          title="No Multi-Platform Strategy Generated Yet"
          description="Select your analyzed business above and click Generate AI Strategy."
        />
      </div>
    );
  }

  const activeStrategy: PlatformCommonFields = strategies[activeTab];
  const chartData = TABS.map((t) => ({
    platform: strategies[t.key].platform,
    sharePct: strategies[t.key].priority_share_pct,
    priority: "Primary" as const,
    cadence: strategies[t.key].suggested_posting_frequency,
    contentPillars: [],
    primaryKpi: strategies[t.key].kpis[0] ?? "",
    tacticalPlaybook: strategies[t.key].messaging_direction,
    provenance: "live_api" as const,
  }));

  return (
    <div className="space-y-6">
      <PageHeader
        title="Multi-Platform Marketing Strategy"
        description="Differentiated channel strategies for Instagram, Facebook, LinkedIn, and Google."
        provenance="live_api"
      />

      <StrategyToolbar onStrategyLoaded={handleLoaded} />

      <div className="grid gap-6 lg:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle>Channel Effort Split</CardTitle>
            <CardDescription>Recommended focus distribution across 4 platforms</CardDescription>
          </CardHeader>
          <CardContent>
            <PlatformDistributionChart data={chartData} />
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Cross-Platform Strategy Matrix</CardTitle>
            <CardDescription>Side-by-side differentiation by audience, cadence, and CTA</CardDescription>
          </CardHeader>
          <CardContent className="overflow-x-auto">
            <table className="w-full min-w-[560px] text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 uppercase text-slate-500">
                  <th className="py-2 pr-3">Platform</th>
                  <th className="py-2 pr-3">Share</th>
                  <th className="py-2 pr-3">Target Persona</th>
                  <th className="py-2 pr-3">Cadence</th>
                  <th className="py-2">Primary CTA</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {TABS.map((t) => {
                  const s = strategies[t.key];
                  return (
                    <tr key={t.key} className="hover:bg-slate-50">
                      <td className="py-2.5 pr-3 font-semibold text-slate-900">{s.platform}</td>
                      <td className="py-2.5 pr-3">
                        <Badge variant="info">{s.priority_share_pct}%</Badge>
                      </td>
                      <td className="py-2.5 pr-3 text-slate-700">{s.target_persona}</td>
                      <td className="py-2.5 pr-3 text-slate-600">{s.suggested_posting_frequency}</td>
                      <td className="py-2.5 text-indigo-700">{s.cta}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </CardContent>
        </Card>
      </div>

      <div className="flex flex-wrap gap-2 border-b border-slate-200 pb-3">
        {TABS.map((tab) => (
          <button
            key={tab.key}
            type="button"
            onClick={() => setActiveTab(tab.key)}
            className={`rounded-lg px-4 py-2 text-sm font-medium transition-colors cursor-pointer ${
              activeTab === tab.key
                ? "bg-indigo-600 text-white shadow-xs"
                : "bg-white text-slate-700 border border-slate-200 hover:bg-slate-50"
            }`}
          >
            {tab.label} ({strategies[tab.key].priority_share_pct}%)
          </button>
        ))}
      </div>

      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <CardTitle>{activeStrategy.platform} Core Playbook</CardTitle>
              <CardDescription>Target Persona: {activeStrategy.target_persona}</CardDescription>
            </div>
            <Badge variant="outline">{activeStrategy.suggested_posting_frequency}</Badge>
          </div>
        </CardHeader>
        <CardContent className="space-y-4 text-sm">
          <div className="grid gap-4 md:grid-cols-2">
            <div className="rounded-lg bg-slate-50 p-3.5">
              <p className="text-xs font-semibold uppercase text-slate-500">Objective</p>
              <p className="mt-1 text-slate-800">{activeStrategy.objective}</p>
            </div>
            <div className="rounded-lg bg-slate-50 p-3.5">
              <p className="text-xs font-semibold uppercase text-slate-500">Messaging Direction</p>
              <p className="mt-1 text-slate-800">{activeStrategy.messaging_direction}</p>
            </div>
          </div>

          <div className="rounded-lg border border-indigo-100 bg-indigo-50/40 p-3.5 text-xs text-indigo-950">
            <strong>Strategic Reasoning:</strong> {activeStrategy.reasoning}
          </div>

          <div className="grid gap-4 md:grid-cols-3 text-xs">
            <div>
              <p className="font-semibold text-slate-700">Content Formats</p>
              <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-600">
                {activeStrategy.recommended_content_formats.map((f) => (
                  <li key={f}>{f}</li>
                ))}
              </ul>
            </div>
            <div>
              <p className="font-semibold text-slate-700">Campaign Ideas</p>
              <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-600">
                {activeStrategy.campaign_ideas.map((c) => (
                  <li key={c}>{c}</li>
                ))}
              </ul>
            </div>
            <div>
              <p className="font-semibold text-slate-700">Directional KPIs (No Guarantees)</p>
              <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-600">
                {activeStrategy.kpis.map((k) => (
                  <li key={k}>{k}</li>
                ))}
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>

      {activeTab === "instagram" && (
        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Formats: Reels, Carousels &amp; Stories</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-xs text-slate-700">
              <p><strong>Reels:</strong> {strategies.instagram.reels_strategy}</p>
              <p><strong>Carousels:</strong> {strategies.instagram.carousel_strategy}</p>
              <p><strong>Stories:</strong> {strategies.instagram.stories_strategy}</p>
              <p><strong>Engagement:</strong> {strategies.instagram.engagement_strategy}</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Pillars, Hashtags &amp; CTAs</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-xs">
              <div className="flex flex-wrap gap-1.5">
                {strategies.instagram.content_pillars.map((p) => (
                  <Badge key={p} variant="info">{p}</Badge>
                ))}
              </div>
              <div className="flex flex-wrap gap-1.5">
                {strategies.instagram.hashtag_suggestions.map((h) => (
                  <Badge key={h} variant="outline">{h}</Badge>
                ))}
              </div>
              <ul className="list-disc pl-4 text-slate-600">
                {strategies.instagram.cta_recommendations.map((c) => (
                  <li key={c}>{c}</li>
                ))}
              </ul>
            </CardContent>
          </Card>
        </div>
      )}

      {activeTab === "facebook" && (
        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Community, Posts &amp; Video</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-xs text-slate-700">
              <p><strong>Community:</strong> {strategies.facebook.community_building_strategy}</p>
              <p><strong>Posts:</strong> {strategies.facebook.post_strategy}</p>
              <p><strong>Video:</strong> {strategies.facebook.video_strategy}</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Facebook Ads &amp; Lead Generation</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-xs text-slate-700">
              <p><strong>Lead Gen:</strong> {strategies.facebook.lead_generation_strategy}</p>
              <ul className="list-disc pl-4 text-slate-600">
                {strategies.facebook.facebook_ads_recommendations.map((r) => (
                  <li key={r}>{r}</li>
                ))}
              </ul>
            </CardContent>
          </Card>
        </div>
      )}

      {activeTab === "linkedin" && (
        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">B2B Authority &amp; Thought Leadership</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-xs text-slate-700">
              <p><strong>Audience Strategy:</strong> {strategies.linkedin.b2b_audience_strategy}</p>
              <p><strong>Company Page:</strong> {strategies.linkedin.company_page_strategy}</p>
              <div className="flex flex-wrap gap-1.5">
                {strategies.linkedin.professional_content_pillars.map((p) => (
                  <Badge key={p} variant="info">{p}</Badge>
                ))}
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Lead Generation &amp; Employer Branding</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-xs text-slate-700">
              <p><strong>Lead Gen:</strong> {strategies.linkedin.lead_generation_strategy}</p>
              <ul className="list-disc pl-4 text-slate-600">
                {strategies.linkedin.thought_leadership_topics.map((t) => (
                  <li key={t}>{t}</li>
                ))}
                {strategies.linkedin.employer_branding_opportunities.map((e) => (
                  <li key={e}>{e}</li>
                ))}
              </ul>
            </CardContent>
          </Card>
        </div>
      )}

      {activeTab === "google" && (
        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Search Ads &amp; Business Profile</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-xs text-slate-700">
              <p><strong>Search Ads:</strong> {strategies.google.google_search_ads_strategy}</p>
              <p><strong>Google Business Profile:</strong> {strategies.google.google_business_profile_recommendations}</p>
              <div className="flex flex-wrap gap-1.5">
                {strategies.google.search_intent_targeting.map((i) => (
                  <Badge key={i} variant="info">{i}</Badge>
                ))}
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Landing Pages &amp; Keyword Groups</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-xs text-slate-700">
              <ul className="list-disc pl-4 text-slate-600">
                {strategies.google.landing_page_recommendations.map((l) => (
                  <li key={l}>{l}</li>
                ))}
              </ul>
              <div className="flex flex-wrap gap-1.5">
                {strategies.google.conversion_focused_keyword_groups.map((k) => (
                  <Badge key={k} variant="outline">{k}</Badge>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
