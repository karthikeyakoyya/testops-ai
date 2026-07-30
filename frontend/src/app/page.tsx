"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import DotGrid from "@/components/charts/DotGrid";
import Card from "@/components/ui/Card";
import StatCard from "@/components/ui/StatCard";
import { StatusPill } from "@/components/ui/StatusPill";
import { getTestRunSummary, getTestRuns } from "@/lib/api";
import { useRequireAuth } from "@/lib/useAuth";
import { logout } from "@/lib/auth";
import { useSelector } from "react-redux";
import type { RootState } from "@/store/store";
import type { TestRunSummary, TestRunListItem } from "@/lib/types";

export default function DashboardPage() {
  const router = useRouter();
  const { checked } = useRequireAuth();
  const user = useSelector((s: RootState) => s.auth.user);
  const [summary, setSummary] = useState<TestRunSummary | null>(null);
  const [runs, setRuns] = useState<TestRunListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!checked) return;
    async function load() {
      try {
        const [summaryData, runsData] = await Promise.all([
          getTestRunSummary(),
          getTestRuns(),
        ]);
        setSummary(summaryData);
        setRuns(runsData.results ?? []);
      } catch (e) {
        setError(
          e instanceof Error
            ? `${e.message} — make sure you're logged in at /admin/ in this browser (session auth).`
            : "Failed to load dashboard data."
        );
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [checked]);

  return (
    <main style={{ minHeight: "100vh" }}>
      {/* Hero */}
      <div style={{ position: "relative", padding: "3rem 2rem 2.5rem", overflow: "hidden" }}>
        <DotGrid />
        <div style={{ position: "relative", maxWidth: 1100, margin: "0 auto" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
            <div>
              <h1 className="display" style={{ fontSize: "2.5rem", margin: 0 }}>
                TestOps AI
              </h1>
              <p style={{ color: "var(--color-ink-muted)", marginTop: "0.5rem", fontSize: "1.05rem" }}>
                AI-orchestrated test execution &amp; failure analytics
              </p>
            </div>
            {user && (
              <div style={{ textAlign: "right" }}>
                <div style={{ fontSize: "0.85rem", marginBottom: "0.4rem" }}>
                  {user.username} <span style={{ color: "var(--color-ink-muted)" }}>({user.role})</span>
                </div>
                <button
                  onClick={() => { logout(); router.push("/login"); }}
                  style={{
                    background: "none", border: "1px solid #E4E2F5", borderRadius: "0.5rem",
                    padding: "0.4rem 0.9rem", fontSize: "0.8rem", cursor: "pointer", color: "var(--color-ink-muted)",
                  }}
                >
                  Sign out
                </button>
              </div>
            )}
          </div>
          <button
            onClick={() => router.push("/query")}
            style={{
              marginTop: "1.25rem", padding: "0.65rem 1.25rem", borderRadius: "0.75rem",
              border: "none", background: "var(--gradient-primary)", color: "white",
              fontWeight: 600, fontSize: "0.9rem", cursor: "pointer",
            }}
          >
            Ask a question about your test data →
          </button>
        </div>
      </div>

      <div style={{ maxWidth: 1100, margin: "0 auto", padding: "0 2rem 3rem" }}>
        {error && (
          <Card>
            <div style={{ color: "var(--color-danger)" }}>{error}</div>
          </Card>
        )}

        {!error && (
          <>
            {/* Stat cards */}
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
                gap: "1rem",
                marginBottom: "2rem",
              }}
            >
              <StatCard label="Total Runs" value={loading ? "—" : summary?.total_runs ?? 0} />
              <StatCard
                label="Passed"
                value={loading ? "—" : summary?.passed ?? 0}
                accentColor="var(--color-success)"
              />
              <StatCard
                label="Failed"
                value={loading ? "—" : summary?.failed ?? 0}
                accentColor="var(--color-danger)"
              />
              <StatCard
                label="Pass Rate"
                value={loading ? "—" : summary?.pass_rate != null ? `${summary.pass_rate}%` : "—"}
              />
            </div>

            {/* Test run history table */}
            <Card padded={false}>
              <div style={{ padding: "1.25rem 1.5rem", borderBottom: "1px solid #EFEFF6" }}>
                <h2 className="display" style={{ fontSize: "1.1rem", margin: 0 }}>
                  Recent Test Runs
                </h2>
              </div>

              {loading && <div style={{ padding: "1.5rem" }}>Loading…</div>}

              {!loading && runs.length === 0 && (
                <div style={{ padding: "1.5rem", color: "var(--color-ink-muted)" }}>
                  No test runs yet. Add some via /admin/ to see them here.
                </div>
              )}

              {!loading && runs.length > 0 && (
                <table style={{ width: "100%", borderCollapse: "collapse" }}>
                  <thead>
                    <tr style={{ textAlign: "left", fontSize: "0.75rem", color: "var(--color-ink-muted)" }}>
                      <th style={{ padding: "0.75rem 1.5rem" }}>Device</th>
                      <th style={{ padding: "0.75rem 1.5rem" }}>Suite</th>
                      <th style={{ padding: "0.75rem 1.5rem" }}>Status</th>
                      <th style={{ padding: "0.75rem 1.5rem" }}>Failed Steps</th>
                      <th style={{ padding: "0.75rem 1.5rem" }}>Started</th>
                    </tr>
                  </thead>
                  <tbody>
                    {runs.map((run) => (
                      <tr
                        key={run.id}
                        onClick={() => router.push(`/runs/${run.id}`)}
                        style={{ borderTop: "1px solid #EFEFF6", cursor: "pointer" }}
                      >
                        <td className="mono" style={{ padding: "0.9rem 1.5rem", fontSize: "0.85rem" }}>
                          {run.device_serial}
                        </td>
                        <td style={{ padding: "0.9rem 1.5rem" }}>{run.suite_name}</td>
                        <td style={{ padding: "0.9rem 1.5rem" }}>
                          <StatusPill status={run.status} />
                        </td>
                        <td style={{ padding: "0.9rem 1.5rem" }}>{run.failed_step_count}</td>
                        <td style={{ padding: "0.9rem 1.5rem", color: "var(--color-ink-muted)", fontSize: "0.85rem" }}>
                          {new Date(run.started_at).toLocaleString()}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </Card>
          </>
        )}
      </div>
    </main>
  );
}
