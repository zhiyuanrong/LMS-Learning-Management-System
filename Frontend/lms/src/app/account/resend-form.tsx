"use client";

import { useActionState, useEffect, useState } from "react";
import { resendAccountEmail } from "./actions";
import type { PendingEmail, PendingKind } from "./pending-email";
import styles from "./account.module.css";

export function ResendForm({ kind, pending }: { kind: PendingKind; pending: PendingEmail }) {
  const [result, resend, sending] = useActionState(resendAccountEmail.bind(null, kind), null);
  const [now, setNow] = useState<number | null>(null);
  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 250);
    return () => window.clearInterval(timer);
  }, []);
  const seconds = now === null ? 60 : Math.max(0, Math.ceil((Math.max(pending.resendAt, result?.resendAt ?? 0) - now) / 1000));
  return (
    <form action={resend} className={`${styles.form} ${styles.verificationForm}`}>
      {result && <p role="status" className={result.error ? styles.error : styles.notice}>{result.message}</p>}
      <button type="submit" disabled={sending || seconds > 0}>
        {sending ? "Sending…" : seconds > 0 ? `Resend in ${seconds}s` : "Resend email"}
      </button>
    </form>
  );
}
