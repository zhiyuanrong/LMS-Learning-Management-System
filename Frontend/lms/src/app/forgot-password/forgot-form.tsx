"use client";

import { useActionState, useState } from "react";
import { forgotPassword } from "../account/actions";
import styles from "../account/account.module.css";

export function ForgotForm() {
  const [email, setEmail] = useState("");
  const [error, submit, pending] = useActionState(forgotPassword, null);
  return (
    <form className={`${styles.form} ${styles.verificationForm}`} action={submit}>
      <div className={styles.field}>
        <label htmlFor="email">Email</label>
        <input id="email" name="email" type="email" autoComplete="email" placeholder="you@example.com" required maxLength={254} value={email} onChange={(event) => setEmail(event.target.value)} readOnly={pending} />
      </div>
      {error && <p className={styles.error} role="alert">{error.error}</p>}
      <button disabled={pending} type="submit">{pending ? "Sending…" : "Send reset link"}</button>
    </form>
  );
}
