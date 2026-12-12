import { Activity, Database, RefreshCw, Sparkles } from "lucide-react";
import { ErrorBanner } from "@/components/common/ErrorBanner";
import { PageHeader } from "@/components/common/PageHeader";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useWorkspace } from "@/context/WorkspaceContext";
import { useHealthCheck } from "@/hooks/useHealthCheck";

export function SettingsPage() {
  const { activeBusiness } = useWorkspace();
  const { health, loading, error, refresh } = useHealthCheck();

  return (
    <div className="space-y-6">
      <PageHeader
        title="Workspace & System Settings"
        description="Live backend API telemetry, database connectivity, and active workspace configuration"
        provenance="live_api"
        actions={
          <Button variant="outline" onClick={() => void refresh()} disabled={loading}>
            <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
            Check Backend Health
          </Button>
        }
      />

      {error && (
        <ErrorBanner
          title="Backend Health Probe Failed"
          message={error}
          onRetry={() => void refresh()}
        />
      )}

      <div className="grid gap-4 sm:grid-cols-3">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-sm text-slate-600">
              <Activity className="h-4 w-4 text-indigo-600" />
              FastAPI Service
            </CardTitle>
            <CardDescription>GET /api/v1/health</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <span className="text-xs text-slate-500">Checking...</span>
            ) : health ? (
              <Badge variant={health.status === "ok" ? "success" : "warning"}>
                {health.status.toUpperCase()} ({health.environment})
              </Badge>
            ) : (
              <Badge variant="destructive">Offline</Badge>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-sm text-slate-600">
              <Database className="h-4 w-4 text-indigo-600" />
              PostgreSQL Database
            </CardTitle>
            <CardDescription>SQLAlchemy + Alembic</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <span className="text-xs text-slate-500">Checking...</span>
            ) : health ? (
              <Badge variant={health.database_connected ? "success" : "warning"}>
                {health.database_connected ? "Connected" : "Not Connected"}
              </Badge>
            ) : (
              <Badge variant="outline">Unknown</Badge>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-sm text-slate-600">
              <Sparkles className="h-4 w-4 text-indigo-600" />
              Gemini AI Key
            </CardTitle>
            <CardDescription>Configured in backend .env only</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <span className="text-xs text-slate-500">Checking...</span>
            ) : health ? (
              <Badge variant={health.gemini_configured ? "success" : "info"}>
                {health.gemini_configured ? "Configured" : "Not Configured"}
              </Badge>
            ) : (
              <Badge variant="outline">Unknown</Badge>
            )}
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Active Workspace Profile</CardTitle>
          <CardDescription>Live PostgreSQL business configuration used across all views</CardDescription>
        </CardHeader>
        <CardContent className="grid gap-4 text-sm sm:grid-cols-2">
          {activeBusiness ? (
            <>
              <div>
                <p className="text-xs text-slate-500">Business Name</p>
                <p className="font-medium text-slate-900">{activeBusiness.name}</p>
              </div>
              <div>
                <p className="text-xs text-slate-500">Website URL</p>
                <p className="font-medium text-slate-900">{activeBusiness.website_url}</p>
              </div>
              <div>
                <p className="text-xs text-slate-500">Industry &amp; Region</p>
                <p className="font-medium text-slate-900">
                  {activeBusiness.industry} • {activeBusiness.target_region}
                </p>
              </div>
              <div>
                <p className="text-xs text-slate-500">Monthly Budget</p>
                <p className="font-medium text-slate-900">
                  {activeBusiness.currency} {activeBusiness.monthly_budget.toLocaleString()}
                </p>
              </div>
              <div className="sm:col-span-2">
                <p className="text-xs text-slate-500">Primary Goal</p>
                <p className="font-medium text-slate-900">{activeBusiness.primary_goal}</p>
              </div>
            </>
          ) : (
            <p className="text-xs text-slate-500">No business selected yet. Analyze a website to begin.</p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
