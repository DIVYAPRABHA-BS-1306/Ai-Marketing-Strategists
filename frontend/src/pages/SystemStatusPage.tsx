import { Activity, Database, Layers, RefreshCw, Sparkles } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useHealthCheck } from "@/hooks/useHealthCheck";

export function SystemStatusPage() {
  const { health, loading, error, refresh } = useHealthCheck();

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div className="space-y-1">
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Platform System Status
          </h1>
          <p className="text-sm text-slate-600">
            Verifying React + TypeScript + Axios connectivity with FastAPI, PostgreSQL, and Gemini.
          </p>
        </div>
        <Button variant="outline" onClick={() => void refresh()} disabled={loading}>
          <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
          Refresh Status
        </Button>
      </div>

      {error && (
        <Card className="border-red-200 bg-red-50">
          <CardContent className="pt-5 text-sm text-red-800">
            Backend connection error: {error}
          </CardContent>
        </Card>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-sm text-slate-600">
              <Activity className="h-4 w-4 text-indigo-600" />
              Backend API
            </CardTitle>
            <CardDescription>FastAPI + Axios</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <span className="text-sm text-slate-500">Checking...</span>
            ) : health ? (
              <Badge variant={health.status === "ok" ? "success" : "warning"}>
                {health.status.toUpperCase()} ({health.environment})
              </Badge>
            ) : (
              <Badge variant="destructive">Unreachable</Badge>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-sm text-slate-600">
              <Database className="h-4 w-4 text-indigo-600" />
              PostgreSQL
            </CardTitle>
            <CardDescription>SQLAlchemy + Alembic</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <span className="text-sm text-slate-500">Checking...</span>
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
              Gemini Engine
            </CardTitle>
            <CardDescription>google-genai integration</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <span className="text-sm text-slate-500">Checking...</span>
            ) : health ? (
              <Badge variant={health.gemini_configured ? "success" : "info"}>
                {health.gemini_configured ? "API Key Configured" : "Fallback Mode Ready"}
              </Badge>
            ) : (
              <Badge variant="outline">Unknown</Badge>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-sm text-slate-600">
              <Layers className="h-4 w-4 text-indigo-600" />
              Schema Version
            </CardTitle>
            <CardDescription>10 Core Domain Models</CardDescription>
          </CardHeader>
          <CardContent>
            <Badge variant="secondary">v{health?.version ?? "0.1.0"}</Badge>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
