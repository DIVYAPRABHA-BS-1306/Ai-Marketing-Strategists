import axios from "axios";
import type { ApiErrorPayload } from "@/types/api";
import type { ContentCalendarRecord, ContentQualityReport, ContentStatus } from "@/types/content";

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
      const msg = error.response?.data?.error?.message ?? error.message ?? "Content API error";
      return Promise.reject(new Error(msg));
    }
    return Promise.reject(error instanceof Error ? error : new Error("Unexpected error"));
  }
);

export async function generate30DayCalendar(businessId: string): Promise<{
  business_id: string;
  strategy_id: string;
  items: ContentCalendarRecord[];
  quality_report: ContentQualityReport;
}> {
  const { data } = await http.post("/api/content/generate", { business_id: businessId });
  return data;
}

export async function fetchContentCalendar(businessId: string): Promise<ContentCalendarRecord[]> {
  const { data } = await http.get<ContentCalendarRecord[]>(`/api/content/calendar/${businessId}`);
  return data;
}

export async function updateContentItem(
  contentId: string,
  patch: Partial<{
    post_title: string;
    caption: string;
    cta: string;
    status: ContentStatus;
  }>
): Promise<ContentCalendarRecord> {
  const { data } = await http.put<ContentCalendarRecord>(`/api/content/${contentId}`, patch);
  return data;
}

export async function regenerateContentItem(contentId: string): Promise<ContentCalendarRecord> {
  const { data } = await http.post<ContentCalendarRecord>(`/api/content/${contentId}/regenerate`);
  return data;
}

export async function deleteContentItem(contentId: string): Promise<void> {
  await http.delete(`/api/content/${contentId}`);
}

export async function createCustomContentItem(payload: {
  business_id: string;
  day_number: number;
  platform: string;
  content_pillar: string;
  content_theme: string;
  content_format: string;
  post_title: string;
  caption: string;
  relevant_hashtags: string[];
  cta: string;
  target_persona: string;
  marketing_objective: string;
  suggested_visual_concept: string;
}): Promise<ContentCalendarRecord> {
  const { data } = await http.post<ContentCalendarRecord>("/api/content/items", payload);
  return data;
}
