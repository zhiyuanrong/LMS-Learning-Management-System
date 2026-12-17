"use client";

import { useActionState } from "react";
import Link from "next/link";
import { submitCredentials } from "./actions";
import styles from "./account.module.css";

export function AccountForm({ signUp }: { signUp: boolean }) {
  const [error, submit, pending] = useActionState(submitCredentials.bind(null, signUp), null);
  return (
    <form action={submit} className={styles.form}>
      {signUp && <label>Username<input name="username" autoComplete="username" required maxLength={150} /></label>}
      <label>Email<input name="email" type="email" autoComplete={signUp ? "email" : "username"} placeholder="you@example.com" required maxLength={254} /></label>
      <label>Password<input name="password" type="password" autoComplete={signUp ? "new-password" : "current-password"} required maxLength={256} /></label>
      {signUp && <label>Confirm password<input name="confirm" type="password" autoComplete="new-password" required maxLength={256} /></label>}
      {error && <p className={styles.error} role="alert">{error}</p>}
      <button type="submit" disabled={pending}>{pending ? "Please wait…" : signUp ? "Create account" : "Sign in"}</button>
      <p className={styles.switch}>
        {signUp ? <>Already have an account? <Link href="/sign-in">Sign in</Link></>
          : <>New to 999 HUB? <Link href="/sign-up">Create an account</Link></>}
      </p>
    </form>
  );
}
