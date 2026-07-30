import Card from "./Card";

export default function StatCard({
  label,
  value,
  accentColor,
}: {
  label: string;
  value: string | number;
  accentColor?: string;
}) {
  return (
    <Card>
      <div style={{ fontSize: "0.8rem", color: "var(--color-ink-muted)", marginBottom: "0.4rem" }}>
        {label}
      </div>
      <div
        className="display"
        style={{ fontSize: "2.25rem", fontWeight: 600, color: accentColor ?? "var(--color-ink)" }}
      >
        {value}
      </div>
    </Card>
  );
}
