import axios from "axios";
import type { ApiErrorPayload } from "@/types/api";
import type {
  BusinessAnalyzeResult,
  BusinessRecord,
  WebsiteAnalysisRecord,
} from "@/types/businessAnalysis";

const API_V1_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";
const BACKEND_ROOT = API_V1_BASE.replace(/\/api\/v1\/?$/, "");

const businessHttp = axios.create({
  baseURL: BACKEND_ROOT,
  timeout: 90000,
  headers: {
    "Content-Type": "application/json",
  },
});

businessHttp.interceptors.response.use(
  (response) => response,
  (error: unknown) => {
    if (axios.isAxiosError<ApiErrorPayload>(error)) {
      const serverMessage = error.response?.data?.error?.message;
      const message = serverMessage ?? error.message ?? "Website analysis request failed.";
      return Promise.reject(new Error(message));
    }
    return Promise.reject(
      error instanceof Error ? error : new Error("Unexpected error analyzing website.")
    );
  }
);

export async function analyzeBusinessWebsite(
  websiteUrl: string,
  options?: {
    business_name?: string;
    industry?: string;
    target_region?: string;
    monthly_budget?: number;
    primary_goal?: string;
  }
): Promise<BusinessAnalyzeResult> {
  const { data } = await businessHttp.post<BusinessAnalyzeResult>("/api/business/analyze", {
    website_url: websiteUrl,
    ...options,
  });
  return data;
}

export async function fetchBusinessById(businessId: string): Promise<BusinessRecord> {
  const { data } = await businessHttp.get<BusinessRecord>(`/api/business/${businessId}`);
  return data;
}

export async function fetchBusinessAnalysis(businessId: string): Promise<WebsiteAnalysisRecord> {
  const { data } = await businessHttp.get<WebsiteAnalysisRecord>(
    `/api/business/${businessId}/analysis`
  );
  return data;
}
