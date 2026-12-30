"use client";

import { useActionState, useState } from "react";
import Link from "next/link";
import { submitCredentials } from "./actions";
import type { AccountError, AccountField } from "./account-types";
import { UsernameFeedback, useUsernameAvailability, usernameBlocked } from "./username-availability";
import { PasswordStrength } from "./password-strength";
import { LegalAcceptanceLine } from "./legal-acceptance";
import styles from "./account.module.css";

const initialValues: Record<AccountField, string> = { username: "", email: "", password: "", confirm: "" };
const fields: AccountField[] = ["username", "email", "password", "confirm"];

export function AccountForm({ signUp, accepted, onAcceptanceChange }: {
  signUp: boolean;
  accepted: boolean;
  onAcceptanceChange: (accepted: boolean) => void;
}) {
  // Controlled fields survive a failed server action; React resets uncontrolled inputs.
  const [values, setValues] = useState(initialValues);
  const [errors, setErrors] = useState<AccountError | null>(null);
  const [passwordFocused, setPasswordFocused] = useState(false);
  const availability = useUsernameAvailability(values.username, false, signUp);
  const [, submit, pending] = useActionState(async (_previous: null, form: FormData) => {
    const result = await submitCredentials(signUp, null, form);
    setErrors(result);
    if (result?.field_errors) {
      // Clear only the rejected fields, plus confirmation if the password itself was rejected.
      setValues((current) => {
        const next = { ...current };
        for (const field of fields) {
          if (field !== "username" && result.field_errors?.[field]?.length && current[field] === form.get(field)) {
            next[field] = "";
            if (field === "password" && current.confirm === form.get("confirm")) next.confirm = "";
          }
        }
        return next;
      });
    }
    return null;
  }, null);

  function change(field: AccountField, value: string) {
    setValues((current) => ({ ...current, [field]: value }));
    setErrors((current) => {
      if (!current) return null;
      const remaining = { ...current.field_errors };
      delete remaining[field];
      if (field === "password") delete remaining.confirm;
      if (!Object.keys(remaining).length) return null;
      return { error: current.error, field_errors: remaining };
    });
  }

  function fieldError(field: AccountField) {
    const messages = errors?.field_errors?.[field];
    return messages?.length ? <p id={`${field}-error`} role="alert" className={styles.error}>{messages.join(" ")}</p> : null;
  }

  const hasError = (field: AccountField) => !!errors?.field_errors?.[field]?.length;
  const showStrength = signUp && (passwordFocused || !!values.password || hasError("password"));
  const mismatch = signUp && !!values.confirm && values.confirm !== values.password;
  const matches = signUp && !!values.confirm && values.confirm === values.password;
  const generalError = errors?.field_errors?.__all__?.join(" ") ?? (
    errors && !fields.some(hasError) ? errors.error : null
  );

  return (
    <form action={submit} className={styles.form}>
      {signUp && <div className={styles.field}>
        <label htmlFor="username">Username</label>
        <input id="username" name="username" autoComplete="username" required maxLength={150} value={values.username} readOnly={pending} onChange={(event) => change("username", event.target.value)} aria-invalid={hasError("username") || ["taken", "invalid"].includes(availability.status)} aria-describedby="username-feedback" />
        <UsernameFeedback id="username-feedback" availability={availability} error={errors?.field_errors?.username?.join(" ")} />
      </div>}
      <div className={styles.field}>
        <label htmlFor="email">Email</label>
        <input id="email" name="email" type="email" autoComplete={signUp ? "email" : "username"} placeholder="you@example.com" required maxLength={254} value={values.email} readOnly={pending} onChange={(event) => change("email", event.target.value)} aria-invalid={hasError("email")} aria-describedby={hasError("email") ? "email-error" : undefined} />
        {fieldError("email")}
      </div>
      <div className={styles.field}>
        <label htmlFor="password">Password</label>
        <input id="password" name="password" type="password" autoComplete={signUp ? "new-password" : "current-password"} required maxLength={256} value={values.password} readOnly={pending} onFocus={() => setPasswordFocused(true)} onBlur={() => setPasswordFocused(false)} onChange={(event) => change("password", event.target.value)} aria-invalid={hasError("password")} aria-describedby={[showStrength ? "password-feedback" : "", hasError("password") ? "password-error" : ""].filter(Boolean).join(" ") || undefined} />
        {showStrength && <PasswordStrength password={values.password} />}
        {fieldError("password")}
      </div>
      {signUp && <div className={styles.field}>
        <label htmlFor="confirm">Confirm password</label>
        <input id="confirm" name="confirm" type="password" autoComplete="new-password" required maxLength={256} value={values.confirm} readOnly={pending} onChange={(event) => change("confirm", event.target.value)} aria-invalid={mismatch || hasError("confirm")} aria-describedby={[mismatch || matches ? "confirm-feedback" : "", hasError("confirm") ? "confirm-error" : ""].filter(Boolean).join(" ") || undefined} />
        {mismatch && <p id="confirm-feedback" className={styles.error}>Passwords do not match.</p>}
        {matches && !hasError("confirm") && <p id="confirm-feedback" className={styles.match}>Passwords match.</p>}
        {fieldError("confirm")}
      </div>}
      {generalError && <p className={styles.error} role="alert">{generalError}</p>}
      <LegalAcceptanceLine accepted={accepted} onChange={onAcceptanceChange} disabled={pending} />
      <button type="submit" disabled={pending || !accepted || (signUp && (usernameBlocked(availability) || hasError("username")))}>{pending ? "Please wait…" : signUp ? "Create account" : "Sign in"}</button>
      {!signUp && <p className={styles.switch}><Link href="/forgot-password">Forgot password?</Link></p>}
      <p className={styles.switch}>
        {signUp ? <>Already have an account? <Link href="/sign-in">Sign in</Link></>
          : <>New to 999 HUB? <Link href="/sign-up">Create an account</Link></>}
      </p>
    </form>
  );
}
