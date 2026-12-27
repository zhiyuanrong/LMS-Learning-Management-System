"use client";

import { useActionState } from "react";
import { verifyEmail } from "../account/actions";
import styles from "../account/account.module.css";

export function VerificationForm({ token }: { token: string }) {
  const [error, verify, verifying] = useActionState(verifyEmail.bind(null, token), null);
  return (
    <form className={`${styles.form} ${styles.verificationForm}`} action={verify}>
      {error && <p role="alert" className={styles.error}>{error}</p>}
      <button disabled={verifying} type="submit">{verifying ? "Verifying…" : "Verify email"}</button>
    </form>
  );
}
