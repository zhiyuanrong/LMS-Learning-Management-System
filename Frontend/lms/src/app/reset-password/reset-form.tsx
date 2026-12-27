"use client";

import { useActionState, useState } from "react";
import Link from "next/link";
import { resetPassword } from "../account/actions";
import { PasswordStrength } from "../account/password-strength";
import type { AccountError } from "../account/account-types";
import styles from "../account/account.module.css";

export function ResetForm({ uid, token }: { uid: string; token: string }) {
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [focused, setFocused] = useState(false);
  const [error, setError] = useState<AccountError | null>(null);
  const [, submit, pending] = useActionState(async (_previous: null, form: FormData) => {
    const result = await resetPassword(uid, token, null, form);
    setError(result);
    if (result?.field_errors?.password) { setPassword(""); setConfirm(""); }
    else if (result?.field_errors?.confirm) setConfirm("");
    return null;
  }, null);
  const showStrength = focused || !!password || !!error?.field_errors?.password;
  if (error?.code === "invalid_reset") return <><p role="alert" className={styles.error}>{error.error}</p><p className={styles.switch}><Link href="/forgot-password">Request a new link</Link></p></>;
  return (
    <form className={`${styles.form} ${styles.verificationForm}`} action={submit}>
      <div className={styles.field}>
        <label htmlFor="password">New password</label>
        <input id="password" name="password" type="password" autoComplete="new-password" required maxLength={256} value={password} readOnly={pending} onFocus={() => setFocused(true)} onBlur={() => setFocused(false)} onChange={(event) => { setPassword(event.target.value); setError(null); }} aria-invalid={!!error?.field_errors?.password} />
        {showStrength && <PasswordStrength password={password} />}
        {error?.field_errors?.password && <p role="alert" className={styles.error}>{error.field_errors.password.join(" ")}</p>}
      </div>
      <div className={styles.field}>
        <label htmlFor="confirm">Confirm new password</label>
        <input id="confirm" name="confirm" type="password" autoComplete="new-password" required maxLength={256} value={confirm} readOnly={pending} onChange={(event) => { setConfirm(event.target.value); setError(null); }} aria-invalid={!!confirm && confirm !== password || !!error?.field_errors?.confirm} />
        {confirm && <p className={confirm === password ? styles.match : styles.error}>{confirm === password ? "Passwords match." : "Passwords do not match."}</p>}
        {error?.field_errors?.confirm && <p role="alert" className={styles.error}>{error.field_errors.confirm.join(" ")}</p>}
      </div>
      {error && !error.field_errors && <p role="alert" className={styles.error}>{error.error}</p>}
      <button disabled={pending} type="submit">{pending ? "Updating…" : "Update password"}</button>
    </form>
  );
}
