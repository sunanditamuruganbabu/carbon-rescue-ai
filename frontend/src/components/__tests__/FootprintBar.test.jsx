import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import FootprintBar from "../components/FootprintBar";

const breakdown = {
  electricity_kg: 1620,
  transport_kg: 887,
  flights_kg: 250,
  diet_kg: 2500,
};
const total = 5257;

describe("FootprintBar", () => {
  it("renders an accessible image role with a descriptive label", () => {
    render(<FootprintBar breakdown={breakdown} total={total} />);
    const bar = screen.getByRole("img");
    expect(bar).toHaveAccessibleName(/Electricity/);
    expect(bar).toHaveAccessibleName(/Transport/);
    expect(bar).toHaveAccessibleName(/Flights/);
    expect(bar).toHaveAccessibleName(/Diet/);
  });

  it("renders nothing when breakdown is missing", () => {
    const { container } = render(<FootprintBar breakdown={null} total={null} />);
    expect(container).toBeEmptyDOMElement();
  });

  it("shows category legend with kg values when not compact", () => {
    render(<FootprintBar breakdown={breakdown} total={total} />);
    expect(screen.getByText("Electricity")).toBeInTheDocument();
    expect(screen.getByText(/1,620 kg/)).toBeInTheDocument();
  });

  it("hides the legend in compact mode", () => {
    render(<FootprintBar breakdown={breakdown} total={total} compact />);
    expect(screen.queryByText("Electricity")).not.toBeInTheDocument();
  });
});
