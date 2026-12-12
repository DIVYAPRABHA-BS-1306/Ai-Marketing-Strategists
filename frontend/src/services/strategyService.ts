import axios from "axios";
import type { ApiErrorPayload } from "@/types/api";
import type { StrategyBundle } from "@/types/strategy";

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
      const msg = error.response?.data?.error?.message ?? error.message ?? "Strategy API error";
      return Promise.reject(new Error(msg));
    }
    return Promise.reject(error instanceof Error ? error : new Error("Unexpected error"));
  }
);

export async function generateStrategy(businessId: string): Promise<StrategyBundle> {
  const { data } = await http.post<StrategyBundle>("/api/strategies/generate", {
    business_id: businessId,
  });
  return data;
}

export async function fetchLatestStrategy(businessId: string): Promise<StrategyBundle> {
  const { data } = await http.get<StrategyBundle>(`/api/strategies/${businessId}/latest`);
  return data;
}
