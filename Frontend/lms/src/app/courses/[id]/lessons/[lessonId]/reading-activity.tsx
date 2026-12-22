"use client";

import { useEffect, useRef, type ReactNode } from "react";
import { recordReading } from "./reading-action";

const REQUIRED_MS = 10_000;
const TOUCH_ACTIVITY_MS = 30_000;
const CHECK_MS = 250;

export function ReadingActivity({ lessonId, enabled, className, children }: {
  lessonId: number;
  enabled: boolean;
  className?: string;
  children: ReactNode;
}) {
  const content = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const region = content.current;
    if (!enabled || !region) return;

    let hovered = false;
    let lastInteraction = -Infinity;
    let activeSince: number | null = null;
    let recorded = false;
    let pending = false;
    let disposed = false;
    let retryAfter = 0;
    // A touch/keyboard/scroll interaction can qualify without a mouse hover.
    const interact = () => { lastInteraction = performance.now(); };
    const enter = (event: PointerEvent) => {
      if (event.pointerType !== "touch") hovered = true;
    };
    const leave = () => { hovered = false; activeSince = null; };
    const touchOrPress = () => { interact(); };
    const reset = () => { activeSince = null; hovered = false; lastInteraction = -Infinity; };
    const visibility = () => { if (document.visibilityState !== "visible") reset(); };
    const inView = () => {
      const rect = region.getBoundingClientRect();
      return rect.bottom > 0 && rect.top < window.innerHeight
        && rect.right > 0 && rect.left < window.innerWidth;
    };
    const scroll = () => { if (inView()) interact(); };
    const key = (event: KeyboardEvent) => {
      if (["ArrowUp", "ArrowDown", "PageUp", "PageDown", "Home", "End", " "].includes(event.key)
          && inView()) interact();
    };

    const check = () => {
      if (recorded || pending || disposed) return;
      const now = performance.now();
      const foreground = document.visibilityState === "visible" && document.hasFocus();
      const participating = (hovered && region.matches(":hover"))
        || now - lastInteraction <= TOUCH_ACTIVITY_MS;
      if (!foreground || !inView() || !participating) {
        activeSince = null;
        return;
      }
      if (activeSince === null) activeSince = now;
      if (now - activeSince < REQUIRED_MS || now < retryAfter) return;

      pending = true;
      void recordReading(lessonId).then((ok) => {
        if (disposed) return;
        if (ok) {
          recorded = true;
          window.clearInterval(timer);
        } else {
          retryAfter = performance.now() + 15_000;
          activeSince = null;
        }
      }).catch(() => {
        retryAfter = performance.now() + 15_000;
        activeSince = null;
      }).finally(() => { pending = false; });
    };

    region.addEventListener("pointerenter", enter);
    region.addEventListener("pointermove", enter);
    region.addEventListener("pointerleave", leave);
    region.addEventListener("pointerdown", touchOrPress);
    region.addEventListener("touchstart", touchOrPress, { passive: true });
    window.addEventListener("scroll", scroll, { passive: true });
    window.addEventListener("keydown", key);
    window.addEventListener("blur", reset);
    document.addEventListener("visibilitychange", visibility);
    const timer = window.setInterval(check, CHECK_MS);

    return () => {
      disposed = true;
      window.clearInterval(timer);
      region.removeEventListener("pointerenter", enter);
      region.removeEventListener("pointermove", enter);
      region.removeEventListener("pointerleave", leave);
      region.removeEventListener("pointerdown", touchOrPress);
      region.removeEventListener("touchstart", touchOrPress);
      window.removeEventListener("scroll", scroll);
      window.removeEventListener("keydown", key);
      window.removeEventListener("blur", reset);
      document.removeEventListener("visibilitychange", visibility);
    };
  }, [lessonId, enabled]);

  return <div ref={content} className={className}>{children}</div>;
}
