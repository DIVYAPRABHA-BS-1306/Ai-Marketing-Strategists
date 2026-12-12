import axios from "axios";
import type { ApiErrorPayload } from "@/types/api";
import type {
  DifferentiatedStrategyResult,
  DualCompareResult,
} from "@/types/competitiveIntelligence";

const API_V1_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";
const BACKEND_ROOT = API_V1_BASE.replace(/\/api\/v1\/?$/, "");

const http = axios.create({
  baseURL: BACKEND_ROOT,
  timeout: 180000,
  headers: { "Content-Type": "application/json" },
});

http.interceptors.response.use(
  (res) => res,
  (error: unknown) => {
    if (axios.isAxiosError<ApiErrorPayload>(error)) {
      const msg = error.response?.data?.error?.message ?? error.message ?? "Comparison API error";
      return Promise.reject(new Error(msg));
    }
    return Promise.reject(error instanceof Error ? error : new Error("Unexpected error"));
  }
);

export async function compareTwoBusinesses(payload: {
  business_a_url: string;
  business_b_url: string;
  industry: string;
  target_market: string;
}): Promise<DualCompareResult> {
  const { data } = await http.post<DualCompareResult>(
    "/api/competitive-intelligence/compare",
    payload
  );
  return data;
}

export async function generateDifferentiatedStrategy(payload: {
  selected_business: "business_a" | "business_b";
  comparison_context: DualCompareResult;
}): Promise<DifferentiatedStrategyResult> {
  const { data } = await http.post<DifferentiatedStrategyResult>(
    "/api/competitive-intelligence/generate-strategy",
    payload
  );
  return data;
}
