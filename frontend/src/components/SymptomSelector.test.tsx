
import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import SymptomSelector from "./SymptomSelector";

describe("SymptomSelector", () => {
  const symptoms = ["fever", "headache", "dry_skin"];

  it("renders available symptoms", () => {
    render(
      <SymptomSelector
        symptoms={symptoms}
        selectedSymptoms={[]}
        onChange={vi.fn()}
      />
    );

    expect(screen.getByText("Fever")).toBeInTheDocument();
    expect(screen.getByText("Headache")).toBeInTheDocument();
    expect(screen.getByText("Dry Skin")).toBeInTheDocument();
  });

  it("filters symptoms using the search input", () => {
    render(
      <SymptomSelector
        symptoms={symptoms}
        selectedSymptoms={[]}
        onChange={vi.fn()}
      />
    );

    fireEvent.change(
      screen.getByPlaceholderText(/search fever/i),
      { target: { value: "head" } }
    );

    expect(screen.getByText("Headache")).toBeInTheDocument();
    expect(screen.queryByText("Fever")).not.toBeInTheDocument();
  });

  it("calls onChange when a symptom is selected", () => {
    const onChange = vi.fn();

    render(
      <SymptomSelector
        symptoms={symptoms}
        selectedSymptoms={[]}
        onChange={onChange}
      />
    );

    fireEvent.click(screen.getByRole("button", { name: /fever/i }));

    expect(onChange).toHaveBeenCalledWith(["fever"]);
  });

  it("removes a selected symptom", () => {
    const onChange = vi.fn();

    render(
      <SymptomSelector
        symptoms={symptoms}
        selectedSymptoms={["fever", "headache"]}
        onChange={onChange}
      />
    );

    fireEvent.click(
      screen.getByRole("button", { name: "Remove Fever" })
    );

    expect(onChange).toHaveBeenCalledWith(["headache"]);
  });

  it("shows an empty state when no symptoms match", () => {
    render(
      <SymptomSelector
        symptoms={symptoms}
        selectedSymptoms={[]}
        onChange={vi.fn()}
      />
    );

    fireEvent.change(
      screen.getByPlaceholderText(/search fever/i),
      { target: { value: "xyz" } }
    );

    expect(screen.getByText("No matching symptoms found.")).toBeInTheDocument();
  });
});
