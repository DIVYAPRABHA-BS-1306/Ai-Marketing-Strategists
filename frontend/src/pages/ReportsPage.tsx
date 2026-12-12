import { useState } from "react";
import { Download, FileSpreadsheet, FileText, Loader2 } from "lucide-react";
import { ErrorBanner } from "@/components/common/ErrorBanner";
import { PageHeader } from "@/components/common/PageHeader";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useWorkspace } from "@/context/WorkspaceContext";
import { downloadReportFile } from "@/services/reportService";

const CSV_EXPORTS = [
  {
    key: "strategy",
    title: "Strategy Summary (CSV)",
    desc: "Brand positioning, USP, value proposition, and differentiation summary.",
  },
  {
    key: "content-calendar",
    title: "30-Day Content Calendar (CSV)",
    desc: "Day-by-day platform, format, title, caption, CTA, and status.",
  },
  {
    key: "competitors",
    title: "Competitor Comparison (CSV)",
    desc: "Competitor positioning, threat scores, strengths, weaknesses, and gaps.",
  },
  {
    key: "seo",
    title: "SEO Recommendations (CSV)",
    desc: "Keywords, search intent, funnel stage, priority score, and landing page ideas.",
  },
  {
    key: "evaluation",
    title: "Strategy Evaluation (CSV)",
    desc: "8-criterion deterministic rubric breakdown and evaluation rationale.",
  },
];

export function ReportsPage() {
  const { businesses, activeBusinessId, activeBusiness, setActiveBusinessId } = useWorkspace();
  const [busyKey, setBusyKey] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleDownload = async (key: string, path: string, filename: string) => {
    setError(null);
    setBusyKey(key);
    try {
      await downloadReportFile(path, filename);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to download report.");
    } finally {
      setBusyKey(null);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Executive Reports & Exports"
        description="Download comprehensive 15-section PDF strategy reports and structured CSV exports."
        provenance="live_api"
      />

      <Card>
        <CardContent className="flex flex-col justify-between gap-3 p-4 sm:flex-row sm:items-center">
          <div className="flex items-center gap-3">
            <span className="text-xs font-semibold uppercase text-slate-500">Target Business</span>
            <select
              value={activeBusinessId}
              onChange={(e) => setActiveBusinessId(e.target.value)}
              className="h-9 rounded-md border border-input bg-white px-3 text-sm sm:w-72"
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
          <Badge variant={activeBusiness ? "success" : "secondary"}>
            {activeBusiness ? `Active: ${activeBusiness.name}` : "No Business Selected"}
          </Badge>
        </CardContent>
      </Card>

      {error && <ErrorBanner title="Export Error" message={error} />}

      <Card className="border-indigo-200 bg-gradient-to-br from-white to-indigo-50/40">
        <CardHeader>
          <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
            <div className="flex items-start gap-3">
              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-indigo-600 text-white">
                <FileText className="h-5 w-5" />
              </div>
              <div>
                <CardTitle>Executive Marketing Strategy Report (PDF)</CardTitle>
                <CardDescription>
                  15-section ReportLab PDF including Executive Summary, Business Profile, Website
                  Audit, Brand Positioning, USP, SWOT, Competitors, Personas, Platform Strategies,
                  30-Day Calendar, SEO, Campaign Budget, Evaluation Score &amp; Recommendations.
                </CardDescription>
              </div>
            </div>
            <Button
              disabled={!activeBusinessId || busyKey !== null}
              onClick={() =>
                void handleDownload(
                  "pdf",
                  `/api/reports/${activeBusinessId}/pdf`,
                  `strategy-report-${activeBusinessId}.pdf`
                )
              }
              className="shrink-0"
            >
              {busyKey === "pdf" ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Download className="h-4 w-4" />
              )}
              Download PDF
            </Button>
          </div>
        </CardHeader>
      </Card>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {CSV_EXPORTS.map((item) => (
          <Card key={item.key} className="flex flex-col justify-between">
            <CardHeader className="pb-3">
              <div className="mb-2 flex h-9 w-9 items-center justify-center rounded-lg bg-emerald-50 text-emerald-600">
                <FileSpreadsheet className="h-4 w-4" />
              </div>
              <CardTitle className="text-base">{item.title}</CardTitle>
              <CardDescription className="text-xs">{item.desc}</CardDescription>
            </CardHeader>
            <CardContent>
              <Button
                variant="outline"
                className="w-full"
                disabled={!activeBusinessId || busyKey !== null}
                onClick={() =>
                  void handleDownload(
                    item.key,
                    `/api/reports/${activeBusinessId}/csv/${item.key}`,
                    `${item.key}-${activeBusinessId}.csv`
                  )
                }
              >
                {busyKey === item.key ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Download className="h-4 w-4" />
                )}
                Export CSV
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
