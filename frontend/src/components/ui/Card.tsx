import type { ReactNode, CSSProperties } from "react";

export default function Card({
  children,
  className = "",
  padded = true,
  style,
}: {
  children: ReactNode;
  className?: string;
  padded?: boolean;
  style?: CSSProperties;
}) {
  return (
    <div
      className={className}
      style={{
        background: "var(--color-surface)",
        borderRadius: "var(--radius-card)",
        boxShadow: "var(--shadow-card)",
        padding: padded ? "1.5rem" : 0,
        ...style,
      }}
    >
      {children}
    </div>
  );
}
