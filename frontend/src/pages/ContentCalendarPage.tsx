import { useEffect, useState, type FormEvent } from "react";
import {
  CalendarDays,
  Download,
  Edit3,
  LayoutGrid,
  Loader2,
  Plus,
  RefreshCw,
  Sparkles,
  Table2,
  Trash2,
} from "lucide-react";
import { EmptyState } from "@/components/common/EmptyState";
import { ErrorBanner } from "@/components/common/ErrorBanner";
import { PageHeader } from "@/components/common/PageHeader";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { useWorkspace } from "@/context/WorkspaceContext";
import {
  createCustomContentItem,
  deleteContentItem,
  fetchContentCalendar,
  generate30DayCalendar,
  regenerateContentItem,
  updateContentItem,
} from "@/services/contentService";
import type { ContentCalendarRecord, ContentStatus } from "@/types/content";

const PLATFORMS = ["ALL", "Instagram", "Facebook", "LinkedIn", "Google Business Profile"];

export function ContentCalendarPage() {
  const { businesses, activeBusinessId, setActiveBusinessId, searchQuery } = useWorkspace();
  const [liveItems, setLiveItems] = useState<ContentCalendarRecord[]>([]);
  const [platformFilter, setPlatformFilter] = useState("ALL");
  const [viewMode, setViewMode] = useState<"calendar" | "table">("calendar");
  const [loading, setLoading] = useState(false);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [editingId, setEditingId] = useState<string | null>(null);
  const [editCaption, setEditCaption] = useState("");
  const [editTitle, setEditTitle] = useState("");

  const [showAddForm, setShowAddForm] = useState(false);
  const [newDay, setNewDay] = useState("1");
  const [newPlatform, setNewPlatform] = useState("Instagram");
  const [newFormat, setNewFormat] = useState("Carousel");
  const [newTitle, setNewTitle] = useState("");
  const [newCaption, setNewCaption] = useState("");
  const [newCta, setNewCta] = useState("Learn more");

  useEffect(() => {
    if (!activeBusinessId) {
      setLiveItems([]);
      return;
    }
    fetchContentCalendar(activeBusinessId)
      .then(setLiveItems)
      .catch(() => setLiveItems([]));
  }, [activeBusinessId]);

  const filtered = liveItems.filter((item) => {
    const matchesPlatform =
      platformFilter === "ALL" ||
      item.platform.toLowerCase().includes(platformFilter.toLowerCase());
    const q = searchQuery.trim().toLowerCase();
    const matchesQuery =
      !q ||
      item.post_title.toLowerCase().includes(q) ||
      item.caption.toLowerCase().includes(q) ||
      item.platform.toLowerCase().includes(q);
    return matchesPlatform && matchesQuery;
  });

  const handleGenerate = async () => {
    if (!activeBusinessId) {
      setError("Analyze a business and generate a strategy first.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const res = await generate30DayCalendar(activeBusinessId);
      setLiveItems(res.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to generate 30-day calendar.");
    } finally {
      setLoading(false);
    }
  };

  const handleCycleStatus = async (item: ContentCalendarRecord) => {
    const next: Record<ContentStatus, ContentStatus> = {
      draft: "approved",
      approved: "published",
      published: "draft",
    };
    setBusyId(item.id);
    try {
      const updated = await updateContentItem(item.id, { status: next[item.status] });
      setLiveItems((prev) => prev.map((x) => (x.id === item.id ? updated : x)));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Status update failed.");
    } finally {
      setBusyId(null);
    }
  };

  const handleSaveEdit = async (id: string) => {
    setBusyId(id);
    try {
      const updated = await updateContentItem(id, {
        post_title: editTitle,
        caption: editCaption,
      });
      setLiveItems((prev) => prev.map((x) => (x.id === id ? updated : x)));
      setEditingId(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save caption.");
    } finally {
      setBusyId(null);
    }
  };

  const handleRegenerate = async (id: string) => {
    setBusyId(id);
    try {
      const updated = await regenerateContentItem(id);
      setLiveItems((prev) => prev.map((x) => (x.id === id ? updated : x)));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to regenerate post.");
    } finally {
      setBusyId(null);
    }
  };

  const handleDelete = async (id: string) => {
    setBusyId(id);
    try {
      await deleteContentItem(id);
      setLiveItems((prev) => prev.filter((x) => x.id !== id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete post.");
    } finally {
      setBusyId(null);
    }
  };

  const handleAddCustom = async (e: FormEvent) => {
    e.preventDefault();
    if (!activeBusinessId) return;
    setError(null);
    try {
      const created = await createCustomContentItem({
        business_id: activeBusinessId,
        day_number: Number(newDay),
        platform: newPlatform,
        content_pillar: "Custom Campaign",
        content_theme: newTitle,
        content_format: newFormat,
        post_title: newTitle,
        caption: newCaption,
        relevant_hashtags: [],
        cta: newCta,
        target_persona: "Primary Persona",
        marketing_objective: "Audience engagement",
        suggested_visual_concept: "Custom branded creative",
      });
      setLiveItems((prev) => [...prev, created].sort((a, b) => a.day_number - b.day_number));
      setShowAddForm(false);
      setNewTitle("");
      setNewCaption("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to add post.");
    }
  };

  const downloadCsv = () => {
    const headers = [
      "Day",
      "Date",
      "Platform",
      "Pillar",
      "Format",
      "Title",
      "Caption",
      "CTA",
      "Persona",
      "Objective",
      "Visual Concept",
      "Status",
    ];
    const rows = filtered.map((c) => [
      String(c.day_number),
      c.scheduled_date ?? "",
      c.platform,
      c.content_pillar,
      c.content_format,
      c.post_title,
      c.caption,
      c.cta,
      c.target_persona,
      c.marketing_objective,
      c.suggested_visual_concept,
      c.status,
    ]);
    const csv = [headers, ...rows]
      .map((r) => r.map((v) => `"${String(v).replace(/"/g, '""')}"`).join(","))
      .join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "30-day-content-calendar.csv";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="30-Day Content Calendar"
        description="Multi-platform daily content plan with inline editing, regeneration, and CSV export."
        provenance="live_api"
        actions={
          <div className="flex flex-wrap gap-2">
            <Button variant="outline" size="sm" onClick={downloadCsv} disabled={filtered.length === 0}>
              <Download className="h-4 w-4" />
              Export CSV
            </Button>
            {liveItems.length > 0 && (
              <Button variant="outline" size="sm" onClick={() => setShowAddForm((p) => !p)}>
                <Plus className="h-4 w-4" />
                Add Post
              </Button>
            )}
            <Button size="sm" onClick={() => void handleGenerate()} disabled={loading || !activeBusinessId}>
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
              Generate 30-Day Calendar
            </Button>
          </div>
        }
      />

      <Card>
        <CardContent className="flex flex-col justify-between gap-3 p-4 lg:flex-row lg:items-center">
          <div className="flex flex-wrap items-center gap-2">
            <select
              value={activeBusinessId}
              onChange={(e) => setActiveBusinessId(e.target.value)}
              className="h-9 rounded-md border border-input bg-white px-3 text-sm"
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
            {PLATFORMS.map((p) => (
              <Button
                key={p}
                size="sm"
                variant={platformFilter === p ? "default" : "outline"}
                onClick={() => setPlatformFilter(p)}
              >
                {p}
              </Button>
            ))}
          </div>

          <div className="flex items-center gap-1.5">
            <Button
              size="sm"
              variant={viewMode === "calendar" ? "default" : "outline"}
              onClick={() => setViewMode("calendar")}
            >
              <LayoutGrid className="h-4 w-4" />
              Calendar
            </Button>
            <Button
              size="sm"
              variant={viewMode === "table" ? "default" : "outline"}
              onClick={() => setViewMode("table")}
            >
              <Table2 className="h-4 w-4" />
              Table
            </Button>
          </div>
        </CardContent>
      </Card>

      {error && <ErrorBanner title="Content Calendar Notice" message={error} />}

      {showAddForm && (
        <Card className="border-indigo-200">
          <CardHeader>
            <CardTitle className="text-base">Add Custom Content Item</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleAddCustom} className="grid gap-3 sm:grid-cols-3">
              <Input type="number" min={1} max={31} value={newDay} onChange={(e) => setNewDay(e.target.value)} placeholder="Day (1-30)" required />
              <Input value={newPlatform} onChange={(e) => setNewPlatform(e.target.value)} placeholder="Platform" required />
              <Input value={newFormat} onChange={(e) => setNewFormat(e.target.value)} placeholder="Format" required />
              <Input className="sm:col-span-2" value={newTitle} onChange={(e) => setNewTitle(e.target.value)} placeholder="Post title" required />
              <Input value={newCta} onChange={(e) => setNewCta(e.target.value)} placeholder="Call to action" required />
              <textarea
                className="sm:col-span-3 rounded-md border border-input p-2 text-sm"
                rows={2}
                value={newCaption}
                onChange={(e) => setNewCaption(e.target.value)}
                placeholder="Caption copy..."
                required
              />
              <Button type="submit" size="sm">Save Custom Post</Button>
            </form>
          </CardContent>
        </Card>
      )}

      {filtered.length === 0 ? (
        <EmptyState
          icon={CalendarDays}
          title="No Calendar Entries Yet"
          description="Generate a Brand Strategy first, then click Generate 30-Day Calendar above."
        />
      ) : viewMode === "table" ? (
        <Card>
          <CardContent className="overflow-x-auto pt-5">
            <table className="w-full min-w-[780px] text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 uppercase text-slate-500">
                  <th className="py-2 pr-3">Day</th>
                  <th className="py-2 pr-3">Platform</th>
                  <th className="py-2 pr-3">Format</th>
                  <th className="py-2 pr-3">Post Title &amp; Caption</th>
                  <th className="py-2 pr-3">CTA</th>
                  <th className="py-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filtered.map((item) => (
                  <tr key={item.id}>
                    <td className="py-2.5 pr-3 font-semibold">
                      Day {item.day_number}
                      {item.scheduled_date && <div className="text-[10px] text-slate-400">{item.scheduled_date}</div>}
                    </td>
                    <td className="py-2.5 pr-3 font-medium text-indigo-700">{item.platform}</td>
                    <td className="py-2.5 pr-3">{item.content_format}</td>
                    <td className="max-w-sm py-2.5 pr-3">
                      <p className="font-semibold text-slate-900">{item.post_title}</p>
                      <p className="line-clamp-2 text-slate-600">{item.caption}</p>
                    </td>
                    <td className="py-2.5 pr-3 text-slate-600">{item.cta}</td>
                    <td className="py-2.5 capitalize">
                      <Badge variant={item.status === "published" ? "success" : item.status === "approved" ? "info" : "secondary"}>
                        {item.status}
                      </Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {filtered.map((item) => (
            <Card key={item.id}>
              <CardHeader className="pb-2">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <Badge variant="outline">
                      Day {item.day_number} {item.scheduled_date ? `• ${item.scheduled_date}` : ""}
                    </Badge>
                    <span className="text-xs font-semibold text-indigo-700">{item.platform}</span>
                    <span className="text-xs text-slate-400">• {item.content_format}</span>
                  </div>
                  <Badge variant={item.status === "published" ? "success" : item.status === "approved" ? "info" : "secondary"} className="capitalize">
                    {item.status}
                  </Badge>
                </div>
                {editingId === item.id ? (
                  <Input value={editTitle} onChange={(e) => setEditTitle(e.target.value)} className="mt-2" />
                ) : (
                  <CardTitle className="mt-2 text-base">{item.post_title}</CardTitle>
                )}
                <CardDescription>
                  Pillar: {item.content_pillar} • Persona: {item.target_persona}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3 text-xs">
                {editingId === item.id ? (
                  <div className="space-y-2">
                    <textarea
                      className="w-full rounded-md border border-input p-2 text-xs"
                      rows={3}
                      value={editCaption}
                      onChange={(e) => setEditCaption(e.target.value)}
                    />
                    <div className="flex gap-2">
                      <Button size="sm" onClick={() => void handleSaveEdit(item.id)} disabled={busyId === item.id}>
                        Save
                      </Button>
                      <Button size="sm" variant="outline" onClick={() => setEditingId(null)}>
                        Cancel
                      </Button>
                    </div>
                  </div>
                ) : (
                  <p className="leading-relaxed text-slate-700">{item.caption}</p>
                )}

                <div className="rounded-lg bg-slate-50 p-2.5 text-slate-600">
                  <p><strong>Visual:</strong> {item.suggested_visual_concept}</p>
                  <p className="mt-0.5"><strong>CTA:</strong> {item.cta}</p>
                </div>

                {item.relevant_hashtags.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    {item.relevant_hashtags.map((h) => (
                      <Badge key={h} variant="outline">{h}</Badge>
                    ))}
                  </div>
                )}

                <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-2.5">
                  <div className="flex gap-1.5">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => {
                        setEditingId(item.id);
                        setEditTitle(item.post_title);
                        setEditCaption(item.caption);
                      }}
                    >
                      <Edit3 className="h-3.5 w-3.5" />
                      Edit
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      disabled={busyId === item.id}
                      onClick={() => void handleRegenerate(item.id)}
                    >
                      <RefreshCw className={`h-3.5 w-3.5 ${busyId === item.id ? "animate-spin" : ""}`} />
                      Regenerate
                    </Button>
                    <Button
                      size="sm"
                      variant="ghost"
                      disabled={busyId === item.id}
                      onClick={() => void handleDelete(item.id)}
                    >
                      <Trash2 className="h-3.5 w-3.5 text-rose-600" />
                    </Button>
                  </div>
                  <Button
                    size="sm"
                    variant="secondary"
                    disabled={busyId === item.id}
                    onClick={() => void handleCycleStatus(item)}
                    className="capitalize"
                  >
                    Mark Next Status
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
