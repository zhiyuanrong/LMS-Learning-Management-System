"use client";

import { useEffect, useState } from "react";
import styles from "./account.module.css";

type Availability = { status: "idle" | "checking" | "available" | "taken" | "invalid" | "error"; message: string };
const format = /^[A-Za-z0-9_.+-]{1,150}$/;
const invalid = { status: "invalid", message: "Use letters, numbers, underscores, dots, hyphens or plus signs (no spaces or @)." } as const;

export function useUsernameAvailability(value: string, editing: boolean, enabled = true): Availability {
  const username = value.trim();
  const [result, setResult] = useState<{ username: string; editing: boolean; availability: Availability } | null>(null);
  useEffect(() => {
    if (!enabled || !format.test(username)) return;
    const controller = new AbortController();
    const timeout = setTimeout(async () => {
      try {
        const params = new URLSearchParams({ username, editing: editing ? "1" : "0" });
        const response = await fetch(`/api/account/username-available?${params}`, { signal: controller.signal, cache: "no-store" });
        if (!response.ok) throw new Error();
        const data = await response.json();
        if (controller.signal.aborted) return;
        setResult({ username, editing, availability: { status: data.available ? "available" : "taken", message: data.message } });
      } catch {
        if (!controller.signal.aborted) setResult({ username, editing, availability: { status: "error", message: "Could not check availability. We’ll check again when you submit." } });
      }
    }, 350);
    return () => { clearTimeout(timeout); controller.abort(); };
  }, [username, editing, enabled]);
  if (!enabled || !username) return { status: "idle", message: "" };
  if (!format.test(username)) return invalid;
  return result?.username === username && result.editing === editing
    ? result.availability : { status: "checking", message: "Checking availability…" };
}

export function usernameBlocked(availability: Availability) {
  return ["idle", "checking", "taken", "invalid"].includes(availability.status);
}

export function UsernameFeedback({ availability, error, id }: { availability: Availability; error?: string; id: string }) {
  const state = error ? "taken" : availability.status;
  if (state === "idle") return null;
  return (
    <div className={styles.usernameFeedback} id={id} role="status" aria-live="polite" data-state={state}>
      <div className={styles.usernameTrack} aria-hidden="true"><span /></div>
      <span>{error || availability.message}</span>
    </div>
  );
}
