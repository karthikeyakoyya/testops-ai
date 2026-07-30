"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useDispatch } from "react-redux";
import Card from "@/components/ui/Card";
import { login } from "@/lib/auth";
import { apiFetch } from "@/lib/api";
import { setUser, type AuthUser } from "@/store/slices/authSlice";

export default function LoginPage() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const router = useRouter();
  const dispatch = useDispatch();

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await login(username, password);
      const user = await apiFetch<AuthUser>("/accounts/me/");
      dispatch(setUser(user));
      router.push("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main
      style={{
        minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center",
      }}
    >
      <Card style={{ width: 360 }}>
        <h1 className="display" style={{ fontSize: "1.4rem", marginBottom: "1.5rem" }}>
          Sign in to TestOps AI
        </h1>

        <form onSubmit={handleSubmit}>
          <label htmlFor="username" style={{ display: "block", fontSize: "0.8rem", color: "var(--color-ink-muted)", marginBottom: "0.3rem" }}>
            Username
          </label>
          <input
            id="username"
            name="username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            style={{
              width: "100%", padding: "0.7rem 0.9rem", borderRadius: "0.6rem",
              border: "1px solid #E4E2F5", marginBottom: "1rem", fontFamily: "var(--font-body)",
            }}
          />

          <label htmlFor="password" style={{ display: "block", fontSize: "0.8rem", color: "var(--color-ink-muted)", marginBottom: "0.3rem" }}>
            Password
          </label>
          <input
            id="password"
            name="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            style={{
              width: "100%", padding: "0.7rem 0.9rem", borderRadius: "0.6rem",
              border: "1px solid #E4E2F5", marginBottom: "1.25rem", fontFamily: "var(--font-body)",
            }}
          />

          {error && (
            <div style={{ color: "var(--color-danger)", fontSize: "0.85rem", marginBottom: "1rem" }}>
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            style={{
              width: "100%", padding: "0.75rem", borderRadius: "0.6rem", border: "none",
              background: "var(--gradient-primary)", color: "white", fontWeight: 600,
              cursor: loading ? "default" : "pointer", opacity: loading ? 0.7 : 1,
            }}
          >
            {loading ? "Signing in…" : "Sign in"}
          </button>
        </form>

        <p style={{ fontSize: "0.75rem", color: "var(--color-ink-muted)", marginTop: "1rem" }}>
          Use your Django admin username/password — same account, now issuing a real JWT.
        </p>
      </Card>
    </main>
  );
}
