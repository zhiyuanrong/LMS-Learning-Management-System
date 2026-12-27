"use client";

import { useActionState } from "react";
import { verifyEmail, resendVerification } from "../account/actions";
import styles from "../account/account.module.css";

export function VerificationForm({ token }: { token: string }) {
  const [error, verify, verifying] = useActionState(verifyEmail.bind(null, token), null);
  const [message, resend, sending] = useActionState(resendVerification, null);
  return (
    <>
      {token && (
        <form className={styles.form} action={verify}>
          {error && <p role="alert" className={styles.error}>{error}</p>}
          <button disabled={verifying} type="submit">{verifying ? "Verifying…" : "Verify email"}</button>
        </form>
      )}
      <form className={`${styles.form} ${styles.verificationForm}`} action={resend}>
        <label>Need a new verification link?
          <input name="email" type="email" autoComplete="email" placeholder="you@example.com" required maxLength={254} />
        </label>
        {message && <p role="status" className={styles.notice}>{message}</p>}
        <button disabled={sending} type="submit">{sending ? "Sending…" : "Resend verification email"}</button>
      </form>
    </>
  );
}
