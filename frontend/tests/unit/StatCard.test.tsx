import { render, screen } from "@testing-library/react";
import StatCard from "@/components/ui/StatCard";

describe("StatCard", () => {
  it("renders the label and value", () => {
    render(<StatCard label="Total Runs" value={42} />);
    expect(screen.getByText("Total Runs")).toBeTruthy();
    expect(screen.getByText("42")).toBeTruthy();
  });

  it("renders string values (e.g. percentages) as-is", () => {
    render(<StatCard label="Pass Rate" value="87.5%" />);
    expect(screen.getByText("87.5%")).toBeTruthy();
  });

  it("renders a loading placeholder without crashing", () => {
    render(<StatCard label="Failed" value="—" />);
    expect(screen.getByText("—")).toBeTruthy();
  });
});
