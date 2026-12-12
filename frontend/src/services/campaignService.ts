import axios from "axios";
import type { ApiErrorPayload } from "@/types/api";
import type { CampaignPlanResult } from "@/types/campaigns";

const API_V1_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";
const BACKEND_ROOT = API_V1_BASE.replace(/\/api\/v1\/?$/, "");

const http = axios.create({
  baseURL: BACKEND_ROOT,
  timeout: 120000,
  headers: { "Content-Type": "application/json" },
});

http.interceptors.response.use(
  (res) => res,
  (error: unknown) => {
    if (axios.isAxiosError<ApiErrorPayload>(error)) {
      const msg = error.response?.data?.error?.message ?? error.message ?? "Campaign API error";
      return Promise.reject(new Error(msg));
    }
    return Promise.reject(error instanceof Error ? error : new Error("Unexpected error"));
  }
);

export async function generateCampaignPlan(payload: {
  business_id: string;
  selected_objectives: string[];
  total_budget: number;
  duration_days: number;
  target_geography: string;
  currency?: string;
  custom_platform_weights?: Record<string, number> | null;
}): Promise<CampaignPlanResult> {
  const { data } = await http.post<CampaignPlanResult>("/api/campaigns/plan", payload);
  return data;
}

export async function fetchCampaignPlan(businessId: string): Promise<CampaignPlanResult> {
  const { data } = await http.get<CampaignPlanResult>(`/api/campaigns/${businessId}`);
  return data;
}
