"use client";

import { useEffect, useState } from "react";
import styles from "../account/account.module.css";

export function VerificationWatch() {
  const [status, setStatus] = useState<"pending" | "unavailable" | "expired">("pending");

  useEffect(() => {
    let stopped = false;
    let timer: number | undefined;
    let request: AbortController | undefined;
    const started = Date.now();

    function clearTimer() {
      window.clearTimeout(timer);
      timer = undefined;
    }

    async function check() {
      clearTimer();
      if (stopped || request || document.visibilityState !== "visible") return;
      const controller = new AbortController();
      request = controller;
      let nextDelay = Date.now() - started < 120_000 ? 8000 : 20_000;
      try {
        const response = await fetch("/api/account/verification-status", {
          cache: "no-store", signal: controller.signal,
        });
        if (!response.ok) throw new Error("Verification status unavailable");
        const result = await response.json();
        if (stopped) return;
        if (result.status === "verified") {
          stopped = true;
          window.location.replace("/sign-in?verified=1");
        } else if (result.status === "expired") {
          stopped = true;
          setStatus("expired");
        } else if (result.status === "pending") {
          setStatus("pending");
        } else {
          throw new Error("Unexpected verification status");
        }
      } catch {
        if (!stopped) {
          setStatus("unavailable");
          nextDelay = 20_000;
        }
      } finally {
        request = undefined;
        if (!stopped && document.visibilityState === "visible") {
          timer = window.setTimeout(check, nextDelay);
        }
      }
    }

    function onVisibilityChange() {
      if (document.visibilityState === "visible") void check();
      else clearTimer();
    }

    document.addEventListener("visibilitychange", onVisibilityChange);
    window.addEventListener("focus", onVisibilityChange);
    void check();
    return () => {
      stopped = true;
      clearTimer();
      request?.abort();
      document.removeEventListener("visibilitychange", onVisibilityChange);
      window.removeEventListener("focus", onVisibilityChange);
    };
  }, []);

  return (
    <p className={styles.notice} role="status">
      {status === "expired"
        ? "Automatic verification checking expired. Sign in to continue or restart checking."
        : status === "unavailable"
          ? "Unable to check verification right now. We’ll keep trying automatically."
          : "You can verify on another device. This page will automatically continue once your email is verified."}
    </p>
  );
}
