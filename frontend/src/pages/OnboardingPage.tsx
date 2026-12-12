import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { CheckCircle2, Globe, Loader2, Rocket, ShieldCheck, Sparkles } from "lucide-react";
import { z } from "zod";
import { ErrorBanner } from "@/components/common/ErrorBanner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Progress } from "@/components/ui/progress";
import { useWorkspace } from "@/context/WorkspaceContext";
import { analyzeBusinessWebsite } from "@/services/businessAnalysisService";
import type { BusinessAnalyzeResult } from "@/types/businessAnalysis";

const onboardingSchema = z.object({
  name: z.string().trim().min(2, "Business name must be at least 2 characters."),
  websiteUrl: z.string().trim().url("Enter a valid URL including https:// or http://"),
  industry: z.string().trim().min(2, "Industry is required."),
  targetRegion: z.string().trim().min(2, "Target region is required."),
  monthlyBudget: z.number().min(100, "Monthly budget must be at least $100."),
  primaryGoal: z.string().trim().min(10, "Describe your primary marketing goal (min 10 chars)."),
});

export function OnboardingPage() {
  const navigate = useNavigate();
  const { refreshBusinesses } = useWorkspace();

  const [name, setName] = useState("");
  const [websiteUrl, setWebsiteUrl] = useState("https://");
  const [industry, setIndustry] = useState("");
  const [targetRegion, setTargetRegion] = useState("North America");
  const [monthlyBudget, setMonthlyBudget] = useState("5000");
  const [primaryGoal, setPrimaryGoal] = useState("");
  const [formError, setFormError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [analyzedResult, setAnalyzedResult] = useState<BusinessAnalyzeResult | null>(null);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setFormError(null);

    const parsed = onboardingSchema.safeParse({
      name,
      websiteUrl,
      industry,
      targetRegion,
      monthlyBudget: Number(monthlyBudget),
      primaryGoal,
    });

    if (!parsed.success) {
      setFormError(parsed.error.issues[0]?.message ?? "Please check your inputs.");
      return;
    }

    setLoading(true);
    setProgress(25);
    const timer = window.setInterval(() => {
      setProgress((prev) => (prev < 85 ? prev + 15 : prev));
    }, 1800);

    try {
      const result = await analyzeBusinessWebsite(parsed.data.websiteUrl, {
        business_name: parsed.data.name,
        industry: parsed.data.industry,
        target_region: parsed.data.targetRegion,
        monthly_budget: parsed.data.monthlyBudget,
        primary_goal: parsed.data.primaryGoal,
      });
      setProgress(100);
      setAnalyzedResult(result);
      await refreshBusinesses(result.business.id);
    } catch (err) {
      setFormError(err instanceof Error ? err.message : "Live website analysis failed.");
    } finally {
      window.clearInterval(timer);
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div className="rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950 to-indigo-900 p-6 text-white shadow-md sm:p-8">
        <div className="flex items-center gap-2 text-indigo-200">
          <Sparkles className="h-4 w-4" />
          <span className="text-xs font-semibold uppercase tracking-wider">
            Live Business Onboarding
          </span>
        </div>
        <h1 className="mt-2 text-2xl font-bold tracking-tight sm:text-3xl">
          Analyze a Real Business Website
        </h1>
        <p className="mt-2 max-w-2xl text-sm text-indigo-100/90">
          Enter your target website URL and marketing objectives. The platform will scrape public
          pages, extract brand &amp; conversion signals, and save the live business profile to
          PostgreSQL.
        </p>
      </div>

      {analyzedResult ? (
        <Card className="border-emerald-200 bg-emerald-50/60">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-emerald-900">
              <CheckCircle2 className="h-5 w-5 text-emerald-600" />
              Live Analysis Complete: {analyzedResult.business.name}
            </CardTitle>
            <CardDescription className="text-emerald-800">
              Saved to PostgreSQL ({analyzedResult.analysis.source_pages.length} public pages
              extracted via {analyzedResult.analysis.extraction_method}). You can now run Competitor
              Discovery, Brand Strategy, 30-Day Calendar, SEO, Campaigns, Evaluation, and PDF
              Export.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-3">
            <Button onClick={() => navigate("/competitor-intelligence")}>
              Discover Competitors Next
            </Button>
            <Button variant="outline" onClick={() => navigate("/brand-strategy")}>
              Generate Brand Strategy
            </Button>
            <Button variant="outline" onClick={() => navigate("/")}>
              Go to Overview
            </Button>
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between gap-2">
              <div>
                <CardTitle>Business &amp; Website Details</CardTitle>
                <CardDescription>
                  Validated input profile sent to the FastAPI + Playwright + Gemini pipeline.
                </CardDescription>
              </div>
              <Badge variant="success">Live Pipeline</Badge>
            </div>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              {formError && <ErrorBanner title="Analysis Error" message={formError} />}

              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-1.5">
                  <Label htmlFor="biz-name">Business Name</Label>
                  <Input
                    id="biz-name"
                    placeholder="e.g. Acme Analytics"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                    disabled={loading}
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="biz-url">Website URL</Label>
                  <div className="relative">
                    <Globe className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-slate-400" />
                    <Input
                      id="biz-url"
                      type="url"
                      className="pl-8"
                      placeholder="https://example.com"
                      value={websiteUrl}
                      onChange={(e) => setWebsiteUrl(e.target.value)}
                      required
                      disabled={loading}
                    />
                  </div>
                </div>
              </div>

              <div className="grid gap-4 sm:grid-cols-3">
                <div className="space-y-1.5">
                  <Label htmlFor="biz-industry">Industry</Label>
                  <Input
                    id="biz-industry"
                    placeholder="e.g. B2B FinTech SaaS"
                    value={industry}
                    onChange={(e) => setIndustry(e.target.value)}
                    required
                    disabled={loading}
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="biz-region">Target Region</Label>
                  <Input
                    id="biz-region"
                    placeholder="e.g. North America"
                    value={targetRegion}
                    onChange={(e) => setTargetRegion(e.target.value)}
                    required
                    disabled={loading}
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="biz-budget">Monthly Budget (USD)</Label>
                  <Input
                    id="biz-budget"
                    type="number"
                    min={100}
                    step={100}
                    value={monthlyBudget}
                    onChange={(e) => setMonthlyBudget(e.target.value)}
                    required
                    disabled={loading}
                  />
                </div>
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="biz-goal">Primary 90-Day Marketing Goal</Label>
                <textarea
                  id="biz-goal"
                  rows={3}
                  disabled={loading}
                  className="w-full rounded-md border border-input bg-white px-3 py-2 text-sm shadow-2xs placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                  placeholder="e.g. Generate 40 qualified enterprise demos per month while reducing blended CAC by 20%."
                  value={primaryGoal}
                  onChange={(e) => setPrimaryGoal(e.target.value)}
                  required
                />
              </div>

              {loading && (
                <div className="space-y-2 rounded-lg border border-indigo-100 bg-indigo-50/50 p-3 text-xs text-indigo-900">
                  <div className="flex justify-between font-medium">
                    <span>Scraping public pages &amp; running Gemini AI audit...</span>
                    <span>{progress}%</span>
                  </div>
                  <Progress value={progress} />
                </div>
              )}

              <div className="flex flex-col justify-between gap-3 rounded-lg bg-slate-50 p-3.5 text-xs text-slate-600 sm:flex-row sm:items-center">
                <div className="flex items-center gap-2">
                  <ShieldCheck className="h-4 w-4 shrink-0 text-indigo-600" />
                  <span>
                    URLs are validated with SSRF protections before crawling. No API keys are
                    exposed in the browser.
                  </span>
                </div>
                <Button type="submit" className="shrink-0" disabled={loading}>
                  {loading ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin" />
                      Analyzing Website...
                    </>
                  ) : (
                    <>
                      <Rocket className="h-4 w-4" />
                      Analyze Website Live
                    </>
                  )}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
