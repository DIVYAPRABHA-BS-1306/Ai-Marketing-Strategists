import axios from "axios";
import type { ApiErrorPayload } from "@/types/api";
import type { BusinessRecord } from "@/types/businessAnalysis";
import type {
  CompetitorCompareResult,
  CompetitorRecord,
  DiscoveredCandidate,
} from "@/types/competitor";

const API_V1_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";
const BACKEND_ROOT = API_V1_BASE.replace(/\/api\/v1\/?$/, "");

const http = axios.create({
  baseURL: BACKEND_ROOT,
  timeout: 90000,
  headers: { "Content-Type": "application/json" },
});

http.interceptors.response.use(
  (res) => res,
  (error: unknown) => {
    if (axios.isAxiosError<ApiErrorPayload>(error)) {
      const msg = error.response?.data?.error?.message ?? error.message ?? "Competitor API error";
      return Promise.reject(new Error(msg));
    }
    return Promise.reject(error instanceof Error ? error : new Error("Unexpected error"));
  }
);

export async function listAnalyzedBusinesses(): Promise<BusinessRecord[]> {
  const { data } = await http.get<BusinessRecord[]>("/api/business");
  return data;
}

export async function discoverCompetitors(
  businessId: string,
  maxResults = 5
): Promise<{ business_id: string; candidates: DiscoveredCandidate[] }> {
  const { data } = await http.post("/api/competitors/discover", {
    business_id: businessId,
    max_results: maxResults,
  });
  return data;
}

export async function analyzeCompetitors(
  businessId: string,
  competitorUrls: string[]
): Promise<CompetitorRecord[]> {
  const { data } = await http.post<CompetitorRecord[]>("/api/competitors/analyze", {
    business_id: businessId,
    competitor_urls: competitorUrls,
  });
  return data;
}

export async function fetchCompetitors(businessId: string): Promise<CompetitorRecord[]> {
  const { data } = await http.get<CompetitorRecord[]>(`/api/competitors/${businessId}`);
  return data;
}

export async function compareCompetitors(businessId: string): Promise<CompetitorCompareResult> {
  const { data } = await http.post<CompetitorCompareResult>("/api/competitors/compare", {
    business_id: businessId,
  });
  return data;
}
