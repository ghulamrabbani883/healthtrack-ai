
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import App from "./App";

import {
    checkBackendHealth,
    fetchPredictionHistory,
    fetchSymptoms,
    predictConditions,
} from "./services/api";

vi.mock("./services/api", () => ({
    checkBackendHealth: vi.fn(),
    fetchPredictionHistory: vi.fn(),
    fetchSymptoms: vi.fn(),
    predictConditions: vi.fn(),
    getApiErrorMessage: vi.fn(
        (_error: unknown, fallback: string) => fallback
    ),
}));

const mockedHealth = vi.mocked(checkBackendHealth);
const mockedSymptoms = vi.mocked(fetchSymptoms);
const mockedHistory = vi.mocked(fetchPredictionHistory);
const mockedPredict = vi.mocked(predictConditions);

describe("HealthTrack application", () => {
    beforeEach(() => {
        vi.clearAllMocks();

        mockedHealth.mockResolvedValue({
            status: "healthy",
            service: "HealthTrack AI",
            model_loaded: true,
        });

        mockedSymptoms.mockResolvedValue([
            "fever",
            "cough",
            "headache",
            "chest_discomfort",
        ]);

        mockedHistory.mockResolvedValue({
            total_returned: 0,
            items: [],
        });
    });

    it("loads the symptom list from the backend", async () => {
        render(<App />);

        expect(await screen.findByText("Fever")).toBeInTheDocument();
        expect(screen.getByText("Cough")).toBeInTheDocument();
        expect(mockedSymptoms).toHaveBeenCalledOnce();
    });

    it("shows validation when the user submits without symptoms", async () => {
        render(<App />);

        // Wait until the backend symptoms have loaded.
        expect(await screen.findByText("Fever")).toBeInTheDocument();

        const analyzeButton = screen.getByRole("button", {
            name: /analyze symptoms/i,
        });

        // Ensure the button is enabled before clicking.
        await waitFor(() => {
            expect(analyzeButton).toBeEnabled();
        });

        fireEvent.click(analyzeButton);

        expect(
            screen.getByText("Please enter at least one symptom")
        ).toBeInTheDocument();

        expect(mockedPredict).not.toHaveBeenCalled();
    });

    it("submits selected symptoms and displays predictions", async () => {
        mockedPredict.mockResolvedValue({
            id: 42,
            symptoms: ["fever", "cough"],
            predictions: [
                { condition: "Influenza", score: 0.8 },
                { condition: "Common Cold", score: 0.15 },
                { condition: "Bronchitis", score: 0.05 },
            ],
            created_at: "2026-12-06T10:00:00",
            disclaimer: "Experimental results. Not a diagnosis.",
        });

        render(<App />);

        fireEvent.click(await screen.findByRole("button", { name: /fever/i }));
        fireEvent.click(screen.getByRole("button", { name: /cough/i }));

        fireEvent.click(
            screen.getByRole("button", { name: /analyze symptoms/i })
        );

        expect(await screen.findByText("Influenza")).toBeInTheDocument();
        expect(screen.getByText("Common Cold")).toBeInTheDocument();

        expect(mockedPredict).toHaveBeenCalledWith({
            symptoms: ["fever", "cough"],
        });
    });

    it("blocks prediction when an urgent symptom is selected", async () => {
        render(<App />);

        fireEvent.click(
            await screen.findByRole("button", { name: /chest discomfort/i })
        );

        expect(
            screen.getByText(/Please prioritize urgent medical care/i)
        ).toBeInTheDocument();

        expect(
            screen.getByRole("button", { name: /analyze symptoms/i })
        ).toBeDisabled();

        expect(mockedPredict).not.toHaveBeenCalled();
    });

    it("shows the prediction failure message when the API fails", async () => {
        mockedPredict.mockRejectedValue(new Error("Network failure"));

        render(<App />);

        fireEvent.click(await screen.findByRole("button", { name: /fever/i }));

        fireEvent.click(
            screen.getByRole("button", { name: /analyze symptoms/i })
        );

        await waitFor(() => {
            expect(
                screen.getByText("Unable to predict conditions at this time")
            ).toBeInTheDocument();
        });
    });
});
