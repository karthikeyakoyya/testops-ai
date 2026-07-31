"use client";

import { useEffect, useRef } from "react";

/**
 * TestOps AI signature element — an ambient dot-grid particle field.
 * Each point represents an individual measurement; points drift slowly and
 * occasionally draw a faint connecting line to a nearby point, suggesting
 * related failures sharing a pattern. Deliberately quiet: used only in the
 * dashboard hero and empty states, never as decoration elsewhere.
 *
 * Respects prefers-reduced-motion — renders a static grid instead of animating.
 */
export default function DotGrid({ className = "" }: { className?: string }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const prefersReducedMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)"
    ).matches;

    let width = 0;
    let height = 0;
    let animationFrame: number;

    type Point = { x: number; y: number; baseX: number; baseY: number; phase: number };
    let points: Point[] = [];

    const resize = () => {
      const parent = canvas.parentElement;
      if (!parent) return;
      width = canvas.width = parent.clientWidth;
      height = canvas.height = parent.clientHeight;

      const spacing = 34;
      points = [];
      for (let x = spacing / 2; x < width; x += spacing) {
        for (let y = spacing / 2; y < height; y += spacing) {
          points.push({
            x, y, baseX: x, baseY: y,
            phase: Math.random() * Math.PI * 2,
          });
        }
      }
    };

    const draw = (t: number) => {
      ctx.clearRect(0, 0, width, height);

      points.forEach((p, i) => {
        if (!prefersReducedMotion) {
          p.x = p.baseX + Math.sin(t / 2200 + p.phase) * 3;
          p.y = p.baseY + Math.cos(t / 2600 + p.phase) * 3;
        }
        ctx.beginPath();
        ctx.arc(p.x, p.y, 1.4, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(109, 90, 230, 0.28)"; // primary-start, low opacity
        ctx.fill();

        // Occasionally connect to a nearby point — suggests pattern clustering
        if (!prefersReducedMotion && i % 47 === 0) {
          const neighbor = points[(i + 13) % points.length];
          if (!neighbor) return;
          const dist = Math.hypot(neighbor.x - p.x, neighbor.y - p.y);
          if (dist < 90) {
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(neighbor.x, neighbor.y);
            ctx.strokeStyle = "rgba(139, 127, 240, 0.12)"; // primary-end, faint
            ctx.lineWidth = 1;
            ctx.stroke();
          }
        }
      });

      if (!prefersReducedMotion) {
        animationFrame = requestAnimationFrame(draw);
      }
    };

    resize();
    window.addEventListener("resize", resize);
    animationFrame = requestAnimationFrame(draw);
    if (prefersReducedMotion) draw(0); // draw once, static

    return () => {
      window.removeEventListener("resize", resize);
      cancelAnimationFrame(animationFrame);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      className={className}
      style={{ position: "absolute", inset: 0, width: "100%", height: "100%", pointerEvents: "none" }}
      aria-hidden="true"
    />
  );
}
