"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Card from "@/components/ui/Card";
import { StatusPill, CategoryPill } from "@/components/ui/StatusPill";
import { getTestRunDetail } from "@/lib/api";
import { useRequireAuth } from "@/lib/useAuth";
import type { TestRunDetail } from "@/lib/types";

const ROUTING_LABELS: Record<string, string> = {
  rerun: "Re-run Test",
  firmware_team: "Route to Firmware Team",
  hardware_inspection: "Flag for Hardware Inspection",
  calibration_check: "Route to Calibration Check",
  no_action: "No Action — Informational",
};

export default function TestRunDetailPage() {
  const params = useParams();
  const router = useRouter();
  const id = params.id as string;
  const { checked } = useRequireAuth();

  const [run, setRun] = useState<TestRunDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!checked) return;
    getTestRunDetail(id)
      .then(setRun)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load test run."))
      .finally(() => setLoading(false));
  }, [id, checked]);

  return (
    <main style={{ maxWidth: 1000, margin: "0 auto", padding: "2.5rem 2rem" }}>
      <button
        onClick={() => router.push("/")}
        style={{
          background: "none", border: "none", cursor: "pointer",
          color: "var(--color-ink-muted)", fontSize: "0.85rem", marginBottom: "1rem", padding: 0,
        }}
      >
        ← Back to dashboard
      </button>

      {loading && <Card>Loading…</Card>}
      {error && <Card><span style={{ color: "var(--color-danger)" }}>{error}</span></Card>}

      {run && (
        <>
          <div style={{ marginBottom: "1.5rem" }}>
            <h1 className="display" style={{ fontSize: "1.75rem", margin: "0 0 0.5rem" }}>
              {run.suite.name}
            </h1>
            <div style={{ display: "flex", gap: "0.75rem", alignItems: "center" }}>
              <StatusPill status={run.status} />
              <span className="mono" style={{ fontSize: "0.85rem", color: "var(--color-ink-muted)" }}>
                {run.device.serial_number} · {run.device.device_type}
                {run.device.revision ? ` Rev ${run.device.revision}` : ""}
              </span>
            </div>
          </div>

          <Card padded={false}>
            <div style={{ padding: "1.1rem 1.5rem", borderBottom: "1px solid #EFEFF6" }}>
              <h2 className="display" style={{ fontSize: "1rem", margin: 0 }}>
                Test Steps
              </h2>
            </div>

            {run.steps.map((step) => (
              <div
                key={step.id}
                style={{
                  padding: "1.25rem 1.5rem",
                  borderBottom: "1px solid #EFEFF6",
                  background: step.passed ? "transparent" : "var(--color-danger-bg)",
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.5rem" }}>
                  <strong>{step.name}</strong>
                  <StatusPill status={step.passed ? "passed" : "failed"} />
                </div>

                <div style={{ fontSize: "0.85rem", color: "var(--color-ink-muted)", marginBottom: step.passed ? 0 : "0.75rem" }}>
                  Expected: <span className="mono">{step.expected_value ?? "—"} {step.unit}</span>
                  {"  ·  "}
                  Measured: <span className="mono">{step.measured_value ?? "—"} {step.unit}</span>
                </div>

                {!step.passed && (
                  <>
                    <div style={{ marginBottom: "0.5rem" }}>
                      <CategoryPill category={step.failure_category} />
                      {step.classification_confidence != null && (
                        <span style={{ marginLeft: "0.5rem", fontSize: "0.75rem", color: "var(--color-ink-muted)" }}>
                          {Math.round(step.classification_confidence * 100)}% confidence
                        </span>
                      )}
                    </div>

                    {step.log_excerpt && (
                      <div className="mono log-excerpt" style={{ fontSize: "0.8rem", color: "var(--color-ink-muted)", marginBottom: "0.75rem" }}>
                        {step.log_excerpt}
                      </div>
                    )}

                    {step.failure_record && (
                      <Card>
                        <div style={{ fontSize: "0.75rem", fontWeight: 600, color: "var(--color-primary-start)", marginBottom: "0.4rem" }}>
                          AI TRIAGE — {ROUTING_LABELS[step.failure_record.routing_action] ?? step.failure_record.routing_action}
                        </div>
                        <div style={{ fontSize: "0.9rem" }}>{step.failure_record.ai_summary}</div>
                      </Card>
                    )}
                  </>
                )}
              </div>
            ))}
          </Card>
        </>
      )}
    </main>
  );
}
