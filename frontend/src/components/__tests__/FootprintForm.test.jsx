import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import FootprintForm, { DEFAULT_FOOTPRINT_INPUT } from "../FootprintForm";

describe("FootprintForm", () => {
  it("associates every input with a visible label (accessibility)", () => {
    render(
      <FootprintForm values={DEFAULT_FOOTPRINT_INPUT} onChange={() => {}} idPrefix="t" />
    );
    expect(screen.getByLabelText(/Electricity use/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Car travel/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Flights/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Diet pattern/)).toBeInTheDocument();
  });

  it("uses unique ids when idPrefix differs, avoiding duplicate-id collisions", () => {
    const { container: a } = render(
      <FootprintForm values={DEFAULT_FOOTPRINT_INPUT} onChange={() => {}} idPrefix="base" />
    );
    const { container: b } = render(
      <FootprintForm values={DEFAULT_FOOTPRINT_INPUT} onChange={() => {}} idPrefix="adj" />
    );
    expect(a.querySelector("#base-electricity")).toBeTruthy();
    expect(b.querySelector("#adj-electricity")).toBeTruthy();
  });

  it("calls onChange with updated field value when input changes", async () => {
    const handleChange = vi.fn();
    const user = userEvent.setup();
    render(
      <FootprintForm values={DEFAULT_FOOTPRINT_INPUT} onChange={handleChange} idPrefix="t" />
    );

    const flightsInput = screen.getByLabelText(/Flights/);
    await user.clear(flightsInput);
    await user.type(flightsInput, "5");

    expect(handleChange).toHaveBeenCalled();
    const lastCall = handleChange.mock.calls.at(-1)[0];
    expect(lastCall.flights_per_year).toBe(5);
  });

  it("changing diet select calls onChange with new diet_type", async () => {
    const handleChange = vi.fn();
    const user = userEvent.setup();
    render(
      <FootprintForm values={DEFAULT_FOOTPRINT_INPUT} onChange={handleChange} idPrefix="t" />
    );

    await user.selectOptions(screen.getByLabelText(/Diet pattern/), "vegan");
    const lastCall = handleChange.mock.calls.at(-1)[0];
    expect(lastCall.diet_type).toBe("vegan");
  });
});
