
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import PredictionResults from "./PredictionResults";
import type { PredictionResponse } from "../types/health";

describe("PredictionResults", () => {
  const result: PredictionResponse = {
    id: 101,
    symptoms: ["fever", "cough"],
    predictions: [
      { condition: "Influenza", score: 0.85 },
      { condition: "Common Cold", score: 0.1 },
      { condition: "Bronchitis", score: 0.05 },
    ],
    created_at: "2026-12-06T10:00:00",
    disclaimer: "These results are experimental and not a diagnosis.",
  };

  it("renders all three predicted conditions", () => {
    render(<PredictionResults result={result} />);

    expect(screen.getByText("Influenza")).toBeInTheDocument();
    expect(screen.getByText("Common Cold")).toBeInTheDocument();
    expect(screen.getByText("Bronchitis")).toBeInTheDocument();
  });

  it("renders scores as percentages", () => {
    render(<PredictionResults result={result} />);

    expect(screen.getByText("85.0%")).toBeInTheDocument();
    expect(screen.getByText("10.0%")).toBeInTheDocument();
    expect(screen.getByText("5.0%")).toBeInTheDocument();
  });

  it("offers a downloadable JSON copy of the results", () => {
    render(<PredictionResults result={result} />);

    const saveLink = screen.getByRole("link", { name: /save results/i });

    expect(saveLink).toHaveAttribute(
      "download",
      "healthtrack-prediction-101.json"
    );

    const encodedJson = saveLink.getAttribute("href")?.split(",")[1];
    expect(JSON.parse(decodeURIComponent(encodedJson ?? ""))).toEqual(result);
  });

  it("renders the medical disclaimer and prediction ID", () => {
    render(<PredictionResults result={result} />);

    expect(
      screen.getByText(result.disclaimer)
    ).toBeInTheDocument();

    expect(screen.getByText(/Prediction ID: 101/)).toBeInTheDocument();
  });
});
