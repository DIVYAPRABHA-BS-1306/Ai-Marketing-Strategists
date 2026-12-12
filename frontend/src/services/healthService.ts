import { apiClient } from "@/services/api";
import type { HealthStatus } from "@/types/api";

export async function fetchHealthStatus(): Promise<HealthStatus> {
  const { data } = await apiClient.get<HealthStatus>("/health");
  return data;
}
