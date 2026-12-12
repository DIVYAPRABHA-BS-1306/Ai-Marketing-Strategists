import axios from "axios";

const API_V1_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";
const BACKEND_ROOT = API_V1_BASE.replace(/\/api\/v1\/?$/, "");

export interface StrategyHistoryResponse {
  business_id: string;
  business_name: string;
  versions: {
    strategy_id: string;
    version: number;
    stage: string;
    brand_positioning: string;
    created_at: string;
    evaluations: {
      evaluation_id: string;
      overall_score: number;
      evaluated_at: string;
    }[];
  }[];
}

export async function fetchStrategyHistory(businessId: string): Promise<StrategyHistoryResponse> {
  const { data } = await axios.get<StrategyHistoryResponse>(
    `${BACKEND_ROOT}/api/reports/${businessId}/history`
  );
  return data;
}

export async function downloadReportFile(
  urlPath: string,
  filename: string
): Promise<void> {
  const response = await axios.get(`${BACKEND_ROOT}${urlPath}`, {
    responseType: "blob",
    timeout: 60000,
  });
  const blobUrl = URL.createObjectURL(response.data as Blob);
  const link = document.createElement("a");
  link.href = blobUrl;
  link.setAttribute("download", filename);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(blobUrl);
}
