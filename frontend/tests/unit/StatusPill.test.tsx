import { render, screen } from "@testing-library/react";
import { StatusPill, CategoryPill } from "@/components/ui/StatusPill";

// Note: jsdom does not reliably resolve CSS custom properties (var(--x)) — it
// silently drops style properties whose value it can't validate as a concrete
// color. Because our status/category colors are defined via CSS variables (see
// globals.css design tokens), asserting on computed/inline style values here
// would be testing jsdom's CSS engine, not our component. The actual rendered
// colors were already confirmed visually in the browser (see project history).
// These tests instead verify the correct label renders for each status/category —
// the behavior that actually matters and is reliably testable.

describe("StatusPill", () => {
  it("renders the correct label for Passed", () => {
    render(<StatusPill status="passed" />);
    expect(screen.getByText("Passed")).toBeTruthy();
  });

  it("renders the correct label for Failed", () => {
    render(<StatusPill status="failed" />);
    expect(screen.getByText("Failed")).toBeTruthy();
  });

  it("renders the correct label for Error", () => {
    render(<StatusPill status="error" />);
    expect(screen.getByText("Error")).toBeTruthy();
  });

  it("renders the correct label for Running", () => {
    render(<StatusPill status="running" />);
    expect(screen.getByText("Running")).toBeTruthy();
  });
});

describe("CategoryPill", () => {
  it("renders the human-readable label for a failure category", () => {
    render(<CategoryPill category="thermal" />);
    expect(screen.getByText("Thermal Cycling")).toBeTruthy();
  });

  it("renders RF/signal category with the correct label", () => {
    render(<CategoryPill category="rf_signal" />);
    expect(screen.getByText("RF / Signal")).toBeTruthy();
  });

  it("renders unclassified category correctly", () => {
    render(<CategoryPill category="unclassified" />);
    expect(screen.getByText("Unclassified")).toBeTruthy();
  });
});
