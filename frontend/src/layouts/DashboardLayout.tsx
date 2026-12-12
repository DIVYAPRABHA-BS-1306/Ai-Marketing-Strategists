import { useState, type ReactNode } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import {
  Award,
  Bell,
  Building2,
  CalendarDays,
  Compass,
  FileBarChart2,
  GitCompare,
  Globe,
  Grid2X2,
  LayoutDashboard,
  Lightbulb,
  Megaphone,
  Menu,
  Plus,
  Search,
  Settings,
  Share2,
  Sparkles,
  Swords,
  Target,
  Users,
  X,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useWorkspace } from "@/context/WorkspaceContext";
import { cn } from "@/utils/cn";

const NAV_ITEMS = [
  { label: "Overview", to: "/", icon: LayoutDashboard },
  { label: "Business Analysis", to: "/business-analysis", icon: Globe },
  { label: "Competitor Intelligence", to: "/competitor-intelligence", icon: Swords },
  { label: "Two-Business Compare", to: "/two-business-compare", icon: GitCompare },
  { label: "Brand Strategy", to: "/brand-strategy", icon: Compass },
  { label: "SWOT Analysis", to: "/swot-analysis", icon: Grid2X2 },
  { label: "Marketing Gaps", to: "/marketing-gaps", icon: Target },
  { label: "Customer Personas", to: "/customer-personas", icon: Users },
  { label: "Growth Opportunities", to: "/growth-opportunities", icon: Lightbulb },
  { label: "Social Media Strategy", to: "/social-media-strategy", icon: Share2 },
  { label: "Content Calendar", to: "/content-calendar", icon: CalendarDays },
  { label: "SEO Intelligence", to: "/seo-intelligence", icon: Search },
  { label: "Campaign Planner", to: "/campaign-planner", icon: Megaphone },
  { label: "Strategy Evaluation", to: "/strategy-evaluation", icon: Award },
  { label: "Reports", to: "/reports", icon: FileBarChart2 },
  { label: "Settings", to: "/settings", icon: Settings },
];

export function DashboardLayout({ children }: { children: ReactNode }) {
  const {
    businesses,
    activeBusinessId,
    activeBusiness,
    setActiveBusinessId,
    searchQuery,
    setSearchQuery,
  } = useWorkspace();
  const navigate = useNavigate();

  const [mobileOpen, setMobileOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);

  const sidebarContent = (
    <div className="flex h-full flex-col bg-slate-950 text-slate-100">
      <div className="flex items-center justify-between border-b border-slate-800 px-4 py-4">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 via-violet-500 to-blue-500 text-white shadow-sm">
            <Sparkles className="h-4 w-4" />
          </div>
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-indigo-300">
              Autonomous AI
            </p>
            <p className="text-sm font-semibold leading-tight text-white">
              Marketing Strategist
            </p>
          </div>
        </div>
        <button
          type="button"
          className="rounded-md p-1 text-slate-400 hover:bg-slate-800 hover:text-white lg:hidden"
          onClick={() => setMobileOpen(false)}
          aria-label="Close navigation"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <div className="p-3">
        <Button
          onClick={() => {
            setMobileOpen(false);
            navigate("/onboarding");
          }}
          className="w-full justify-center bg-gradient-to-r from-indigo-600 to-violet-600 text-white hover:from-indigo-500 hover:to-violet-500"
        >
          <Plus className="h-4 w-4" />
          New Business Analysis
        </Button>
      </div>

      <nav className="flex-1 space-y-0.5 overflow-y-auto px-3 pb-4">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                cn(
                  "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                  isActive
                    ? "bg-indigo-600/20 text-white ring-1 ring-indigo-500/40"
                    : "text-slate-300 hover:bg-slate-900 hover:text-white"
                )
              }
            >
              <Icon className="h-4 w-4 shrink-0 text-indigo-300" />
              <span className="truncate">{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      <div className="border-t border-slate-800 p-3">
        <div className="rounded-lg bg-slate-900 p-3 text-xs text-slate-300">
          <p className="font-semibold text-emerald-400">Live PostgreSQL Mode</p>
          <p className="mt-0.5 text-slate-400">
            All modules are synced to your active business in PostgreSQL.
          </p>
        </div>
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-900">
      {/* Desktop Sidebar */}
      <aside className="hidden w-64 shrink-0 lg:block">{sidebarContent}</aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-950/60 backdrop-blur-xs"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-10 w-72 max-w-[85vw]">{sidebarContent}</aside>
        </div>
      )}

      {/* Main Column */}
      <div className="flex min-w-0 flex-1 flex-col">
        {/* Top Navigation Bar */}
        <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur-xs">
          <div className="flex h-16 items-center justify-between gap-3 px-4 sm:px-6">
            <div className="flex items-center gap-3">
              <button
                type="button"
                className="rounded-md border border-slate-200 p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
                onClick={() => setMobileOpen(true)}
                aria-label="Open navigation"
              >
                <Menu className="h-4 w-4" />
              </button>

              {/* Workspace Selector */}
              <div className="flex items-center gap-2">
                <Building2 className="hidden h-4 w-4 text-indigo-600 sm:block" />
                <select
                  aria-label="Workspace selector"
                  value={activeBusinessId}
                  onChange={(e) => setActiveBusinessId(e.target.value)}
                  className="h-9 max-w-[260px] rounded-lg border border-slate-200 bg-white px-2.5 text-sm font-medium text-slate-800 shadow-2xs focus:border-indigo-500 focus:outline-none"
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
                {activeBusiness && (
                  <Badge variant="success" className="hidden md:inline-flex">
                    Live Business
                  </Badge>
                )}
              </div>
            </div>

            {/* Search + Notifications + Profile */}
            <div className="flex items-center gap-2 sm:gap-3">
              <div className="relative hidden w-56 md:block lg:w-64">
                <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-slate-400" />
                <Input
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search keywords, content..."
                  className="pl-8"
                />
              </div>

              {/* Notifications */}
              <div className="relative">
                <Button
                  variant="outline"
                  size="icon"
                  aria-label="Notifications"
                  onClick={() => {
                    setNotifOpen((prev) => !prev);
                    setProfileOpen(false);
                  }}
                >
                  <Bell className="h-4 w-4 text-slate-600" />
                </Button>
                {notifOpen && (
                  <div className="absolute right-0 mt-2 w-80 rounded-xl border border-slate-200 bg-white p-3 shadow-lg">
                    <div className="mb-2 flex items-center justify-between">
                      <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                        Recent Notifications
                      </p>
                      <Badge variant="success">Live</Badge>
                    </div>
                    <div className="space-y-2">
                      {activeBusiness ? (
                        <div className="rounded-lg bg-slate-50 p-2.5 text-xs">
                          <p className="font-medium text-slate-800">
                            Active workspace: {activeBusiness.name}
                          </p>
                          <p className="mt-0.5 text-slate-500">{activeBusiness.website_url}</p>
                        </div>
                      ) : (
                        <p className="text-xs text-slate-500">No analyzed businesses yet.</p>
                      )}
                    </div>
                  </div>
                )}
              </div>

              {/* User Profile */}
              <div className="relative">
                <button
                  type="button"
                  onClick={() => {
                    setProfileOpen((prev) => !prev);
                    setNotifOpen(false);
                  }}
                  className="flex items-center gap-2 rounded-full border border-slate-200 bg-white py-1 pl-1 pr-2.5 text-left hover:bg-slate-50"
                >
                  <span className="flex h-7 w-7 items-center justify-center rounded-full bg-indigo-950 text-xs font-semibold text-white">
                    MS
                  </span>
                  <span className="hidden text-xs font-medium text-slate-700 sm:block">
                    Marketing Lead
                  </span>
                </button>
                {profileOpen && (
                  <div className="absolute right-0 mt-2 w-52 rounded-xl border border-slate-200 bg-white p-2 shadow-lg">
                    <div className="border-b border-slate-100 px-2.5 py-2">
                      <p className="text-xs font-semibold text-slate-900">Marketing Lead</p>
                      <p className="text-xs text-slate-500">strategist@sparkdigit.local</p>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        setProfileOpen(false);
                        navigate("/settings");
                      }}
                      className="mt-1 flex w-full items-center gap-2 rounded-lg px-2.5 py-2 text-xs font-medium text-slate-700 hover:bg-slate-100"
                    >
                      <Settings className="h-3.5 w-3.5" />
                      Workspace &amp; API Settings
                    </button>
                  </div>
                )}
              </div>
            </div>
          </div>
        </header>

        {/* Main Content Area */}
        <main className="mx-auto w-full max-w-7xl flex-1 p-4 sm:p-6 lg:p-8">{children}</main>
      </div>
    </div>
  );
}
