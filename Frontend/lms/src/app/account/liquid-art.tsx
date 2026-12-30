"use client";

import { useEffect, useRef } from "react";
import { createLiquidRenderer } from "./liquid-art-renderer";
import styles from "./account.module.css";

export function LiquidArt() {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas || typeof ResizeObserver === "undefined") return;
    const allowed = window.matchMedia("(min-width: 42.01rem) and (prefers-reduced-motion: no-preference)");
    let stop = () => {};

    function start() {
      if (!canvas || !allowed.matches) return;
      let disposed = false;
      let renderer: ReturnType<typeof createLiquidRenderer> = null;
      let frame = 0;
      let phase = 0;
      let lastPaint = 0;
      let sized = false;
      const image = new window.Image();

      function pause() {
        cancelAnimationFrame(frame);
        frame = 0;
        lastPaint = 0;
      }

      function tick(now: number) {
        frame = 0;
        if (disposed || !renderer || !sized || document.hidden) return;
        // Draw at roughly 30fps and advance only while the tab is visible.
        if (!lastPaint || now - lastPaint >= 32) {
          const delta = lastPaint ? Math.min(now - lastPaint, 80) : 0;
          phase = (phase + delta * 0.00023) % (2 * Math.PI);
          lastPaint = now;
          if (!renderer.draw(phase)) {
            canvas?.removeAttribute("data-ready");
            return;
          }
          if (canvas?.dataset.ready !== "true") canvas?.setAttribute("data-ready", "true");
        }
        frame = requestAnimationFrame(tick);
      }

      function resume() {
        if (!frame && !disposed && renderer && sized && !document.hidden) {
          frame = requestAnimationFrame(tick);
        }
      }

      function resize() {
        if (!renderer || !canvas) return;
        const { width, height } = canvas.getBoundingClientRect();
        sized = renderer.resize(width, height);
        if (!sized) pause();
        else resume();
      }

      function visibility() {
        if (document.hidden) pause();
        else resume();
      }

      function contextLost() {
        pause();
        sized = false;
        canvas?.removeAttribute("data-ready");
      }

      const observer = new ResizeObserver(resize);
      observer.observe(canvas);
      canvas.addEventListener("webglcontextlost", contextLost);
      document.addEventListener("visibilitychange", visibility);

      image.onload = () => {
        if (disposed || !canvas) return;
        try {
          renderer = createLiquidRenderer(canvas, image);
          resize();
        } catch {
          // The original CSS artwork remains visible when WebGL is unavailable.
          renderer?.dispose();
          renderer = null;
        }
      };
      image.src = "/brand/abstract-art.jpg";

      stop = () => {
        disposed = true;
        pause();
        observer.disconnect();
        document.removeEventListener("visibilitychange", visibility);
        canvas.removeEventListener("webglcontextlost", contextLost);
        canvas.removeAttribute("data-ready");
        image.onload = null;
        renderer?.dispose();
      };
    }

    function syncMotion() {
      stop();
      stop = () => {};
      start();
    }
    allowed.addEventListener("change", syncMotion);
    syncMotion();

    return () => {
      stop();
      allowed.removeEventListener("change", syncMotion);
    };
  }, []);

  return <canvas ref={ref} className={styles.liquidArt} aria-hidden="true" />;
}
