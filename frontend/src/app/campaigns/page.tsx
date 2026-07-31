"use client";

import { useRouter } from "next/navigation";
import Card from "@/components/ui/Card";
import { useRequireAuth } from "@/lib/useAuth";

// TODO: campaign summary + pass-rate views (grouping test runs into validation
// cycles). Backend model and pass_rate calculation already exist in
// apps/campaigns/models.py — this page just needs the frontend built out.
export default function CampaignsPage() {
  useRequireAuth();
  const router = useRouter();

  return (
    <main style={{ maxWidth: 800, margin: "0 auto", padding: "3rem 2rem" }}>
      <button
        onClick={() => router.push("/")}
        style={{ background: "none", border: "none", cursor: "pointer", color: "var(--color-ink-muted)", fontSize: "0.85rem", marginBottom: "1.5rem", padding: 0 }}
      >
        ← Back to dashboard
      </button>
      <Card>
        <h1 className="display" style={{ fontSize: "1.4rem", marginBottom: "0.5rem" }}>
          Campaigns
        </h1>
        <p style={{ color: "var(--color-ink-muted)" }}>
          Campaign summary view coming soon — test runs can already be grouped into
          campaigns via the API and admin panel.
        </p>
      </Card>
    </main>
  );
}
