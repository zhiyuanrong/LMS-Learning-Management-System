"use client";

import { useState } from "react";
import styles from "../../course-detail.module.css";

export function CopyCode({ code }: { code: string }) {
  const [status, setStatus] = useState("Copy");

  async function copy() {
    try {
      await navigator.clipboard.writeText(code);
      setStatus("Copied");
    } catch {
      setStatus("Select code to copy");
    }
  }

  return (
    <button type="button" className={styles.copyCode} onClick={copy}>
      <span aria-live="polite">{status}</span>
    </button>
  );
}
