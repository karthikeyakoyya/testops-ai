"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useDispatch, useSelector } from "react-redux";
import Card from "@/components/ui/Card";
import { StatusPill } from "@/components/ui/StatusPill";
import { postNaturalLanguageQuery } from "@/lib/api";
import { useRequireAuth } from "@/lib/useAuth";
import { addQuery } from "@/store/slices/queryHistorySlice";
import type { RootState } from "@/store/store";
import type { NLQueryResponse } from "@/lib/types";

export default function QueryPage() {
  useRequireAuth();
  const [input, setInput] = useState("");
  const [result, setResult] = useState<NLQueryResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const dispatch = useDispatch();
  const router = useRouter();
  const history = useSelector((s: RootState) => s.queryHistory.entries);

  async function runQuery(query: string) {
    if (!query.trim()) return;
    setLoading(true);
    try {
      const response = await postNaturalLanguageQuery(query);
      setResult(response);
      dispatch(addQuery({ query, understood: response.understood }));
    } catch (e) {
      setResult({
        understood: false,
        message: e instanceof Error ? e.message : "Something went wrong reaching the server.",
      });
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{ maxWidth: 800, margin: "0 auto", padding: "3rem 2rem" }}>
      <button
        onClick={() => router.push("/")}
        style={{ background: "none", border: "none", cursor: "pointer", color: "var(--color-ink-muted)", fontSize: "0.85rem", marginBottom: "1.5rem", padding: 0 }}
      >
        ← Back to dashboard
      </button>

      <h1 className="display" style={{ fontSize: "1.75rem", marginBottom: "0.4rem" }}>
        Ask about your test data
      </h1>
      <p style={{ color: "var(--color-ink-muted)", marginBottom: "1.5rem" }}>
        e.g. &ldquo;show me thermal failures from this week&rdquo;
      </p>

      <div style={{ display: "flex", gap: "0.75rem", marginBottom: "1.5rem" }}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && runQuery(input)}
          placeholder="Ask a question…"
          style={{
            flex: 1, padding: "0.85rem 1.1rem", borderRadius: "0.75rem",
            border: "1px solid #E4E2F5", fontSize: "0.95rem", fontFamily: "var(--font-body)",
          }}
        />
        <button
          onClick={() => runQuery(input)}
          disabled={loading}
          style={{
            padding: "0 1.5rem", borderRadius: "0.75rem", border: "none",
            background: "var(--gradient-primary)", color: "white", fontWeight: 600,
            cursor: loading ? "default" : "pointer", opacity: loading ? 0.7 : 1,
          }}
        >
          {loading ? "Asking…" : "Ask"}
        </button>
      </div>

      {result && (
        <Card style={{ marginBottom: "1.5rem" }}>
          {!result.understood ? (
            <div style={{ color: "var(--color-ink-muted)" }}>
              {result.message ?? "I couldn't understand that."}
            </div>
          ) : (
            <>
              <div style={{ fontSize: "0.75rem", color: "var(--color-ink-muted)", marginBottom: "0.75rem" }}>
                Parsed as: <span className="mono">{JSON.stringify(result.parsed_filter)}</span>
              </div>
              {result.results && result.results.length === 0 && (
                <div>No matching test runs.</div>
              )}
              {result.results?.map((run) => (
                <div
                  key={run.id}
                  onClick={() => router.push(`/runs/${run.id}`)}
                  style={{
                    display: "flex", justifyContent: "space-between", alignItems: "center",
                    padding: "0.75rem 0", borderTop: "1px solid #EFEFF6", cursor: "pointer",
                  }}
                >
                  <div>
                    <span className="mono" style={{ fontSize: "0.85rem" }}>{run.device_serial}</span>
                    {"  ·  "}
                    {run.suite_name}
                  </div>
                  <StatusPill status={run.status} />
                </div>
              ))}
            </>
          )}
        </Card>
      )}

      {history.length > 0 && (
        <div>
          <div style={{ fontSize: "0.75rem", color: "var(--color-ink-muted)", marginBottom: "0.5rem" }}>
            Recent queries
          </div>
          {history.slice(0, 5).map((h, i) => (
            <button
              key={i}
              onClick={() => { setInput(h.query); runQuery(h.query); }}
              style={{
                display: "block", background: "none", border: "none", textAlign: "left",
                padding: "0.4rem 0", cursor: "pointer", color: "var(--color-ink-muted)", fontSize: "0.85rem",
              }}
            >
              {h.understood ? "✓" : "?"} {h.query}
            </button>
          ))}
        </div>
      )}
    </main>
  );
}
