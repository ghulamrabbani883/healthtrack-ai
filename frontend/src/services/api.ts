
import axios from "axios";

import type {
  HealthResponse,
  PredictionHistoryResponse,
  PredictionRequest,
  PredictionResponse,
  SymptomsResponse,
} from "../types/health";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1",
  timeout: 10000,
  headers: {
    "Content-Type": "application/json",
  },
});

export function getApiErrorMessage(
  error: unknown,
  fallback: string
): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;

    if (typeof detail === "string") {
      return detail;
    }

    if (Array.isArray(detail)) {
      return detail
        .map((item) => item.msg || "Invalid input")
        .join(", ");
    }
  }

  return fallback;
}

export async function checkBackendHealth(): Promise<HealthResponse> {
  const response = await api.get<HealthResponse>("/health");
  return response.data;
}

export async function fetchSymptoms(): Promise<string[]> {
  const response = await api.get<SymptomsResponse>("/symptoms");
  return response.data.symptoms;
}

export async function predictConditions(
  payload: PredictionRequest
): Promise<PredictionResponse> {
  const response = await api.post<PredictionResponse>(
    "/predict",
    payload
  );

  return response.data;
}

export async function fetchPredictionHistory(
  limit = 10,
  offset = 0
): Promise<PredictionHistoryResponse> {
  const response = await api.get<PredictionHistoryResponse>(
    "/history",
    {
      params: { limit, offset },
    }
  );

  return response.data;
}
