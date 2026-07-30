import type { TestRunStatus, FailureCategory } from "@/lib/types";

const STATUS_STYLES: Record<TestRunStatus, { bg: string; fg: string; label: string }> = {
  passed: { bg: "var(--color-success-bg)", fg: "var(--color-success)", label: "Passed" },
  failed: { bg: "var(--color-danger-bg)", fg: "var(--color-danger)", label: "Failed" },
  error: { bg: "var(--color-danger-bg)", fg: "var(--color-danger)", label: "Error" },
  running: { bg: "#EEF2FF", fg: "var(--color-primary-start)", label: "Running" },
};

const CATEGORY_LABELS: Record<FailureCategory, string> = {
  thermal: "Thermal Cycling",
  calibration: "Calibration Drift",
  rf_signal: "RF / Signal",
  firmware: "Firmware",
  power: "Power / Voltage",
  intermittent: "Intermittent",
  mechanical: "Mechanical",
  unclassified: "Unclassified",
};

export function StatusPill({ status }: { status: TestRunStatus }) {
  const s = STATUS_STYLES[status];
  return (
    <span
      style={{
        display: "inline-block",
        padding: "0.25rem 0.75rem",
        borderRadius: "var(--radius-pill)",
        background: s.bg,
        color: s.fg,
        fontSize: "0.75rem",
        fontWeight: 600,
      }}
    >
      {s.label}
    </span>
  );
}

export function CategoryPill({ category }: { category: FailureCategory }) {
  return (
    <span
      className="mono"
      style={{
        display: "inline-block",
        padding: "0.2rem 0.6rem",
        borderRadius: "var(--radius-pill)",
        background: "#F3F1FE",
        color: "var(--color-primary-start)",
        fontSize: "0.7rem",
      }}
    >
      {CATEGORY_LABELS[category]}
    </span>
  );
}
