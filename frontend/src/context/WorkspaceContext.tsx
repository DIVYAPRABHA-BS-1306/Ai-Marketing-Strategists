import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { listAnalyzedBusinesses } from "@/services/competitorService";
import type { BusinessRecord } from "@/types/businessAnalysis";

interface WorkspaceContextValue {
  businesses: BusinessRecord[];
  activeBusinessId: string;
  activeBusiness: BusinessRecord | null;
  setActiveBusinessId: (id: string) => void;
  refreshBusinesses: (selectId?: string) => Promise<void>;
  loadingBusinesses: boolean;
  businessesError: string | null;
  searchQuery: string;
  setSearchQuery: (q: string) => void;
}

const WorkspaceContext = createContext<WorkspaceContextValue | null>(null);

export function WorkspaceProvider({ children }: { children: ReactNode }) {
  const [businesses, setBusinesses] = useState<BusinessRecord[]>([]);
  const [activeBusinessId, setActiveBusinessId] = useState<string>("");
  const [loadingBusinesses, setLoadingBusinesses] = useState<boolean>(true);
  const [businessesError, setBusinessesError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");

  const refreshBusinesses = useCallback(async (selectId?: string) => {
    setLoadingBusinesses(true);
    setBusinessesError(null);
    try {
      const rows = await listAnalyzedBusinesses();
      setBusinesses(rows);
      if (selectId && rows.some((b) => b.id === selectId)) {
        setActiveBusinessId(selectId);
      } else {
        setActiveBusinessId((prev) =>
          prev && rows.some((b) => b.id === prev) ? prev : rows[0]?.id ?? ""
        );
      }
    } catch (err) {
      setBusinessesError(
        err instanceof Error ? err.message : "Failed to load businesses from backend."
      );
    } finally {
      setLoadingBusinesses(false);
    }
  }, []);

  useEffect(() => {
    void refreshBusinesses();
  }, [refreshBusinesses]);

  const activeBusiness =
    businesses.find((b) => b.id === activeBusinessId) ?? businesses[0] ?? null;

  return (
    <WorkspaceContext.Provider
      value={{
        businesses,
        activeBusinessId: activeBusiness?.id ?? "",
        activeBusiness,
        setActiveBusinessId,
        refreshBusinesses,
        loadingBusinesses,
        businessesError,
        searchQuery,
        setSearchQuery,
      }}
    >
      {children}
    </WorkspaceContext.Provider>
  );
}

export function useWorkspace() {
  const ctx = useContext(WorkspaceContext);
  if (!ctx) {
    throw new Error("useWorkspace must be used inside WorkspaceProvider");
  }
  return ctx;
}
