"use client";

import { useActionState } from "react";
import { confirmEmailChange } from "../account/actions";
import styles from "../account/account.module.css";

export function ConfirmEmailForm({ token }: { token: string }) {
  const [error, confirm, pending] = useActionState(confirmEmailChange.bind(null, token), null);
  return (
    <form className={`${styles.form} ${styles.verificationForm}`} action={confirm}>
      {error && <p role="alert" className={styles.error}>{error}</p>}
      <button type="submit" disabled={pending}>{pending ? "Confirming…" : "Confirm email change"}</button>
    </form>
  );
}
