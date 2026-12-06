
export interface PredictionRequest {
  symptoms: string[];
}

export interface ConditionPrediction {
  condition: string;
  score: number;
}

export interface PredictionResponse {
  id: number;
  symptoms: string[];
  predictions: ConditionPrediction[];
  created_at: string;
  disclaimer: string;
}

export interface PredictionHistoryItem {
  id: number;
  symptoms: string[];
  predictions: ConditionPrediction[];
  created_at: string;
}

export interface PredictionHistoryResponse {
  total_returned: number;
  items: PredictionHistoryItem[];
}

export interface SymptomsResponse {
  symptoms: string[];
}

export interface HealthResponse {
  status: string;
  service: string;
  model_loaded: boolean;
}
