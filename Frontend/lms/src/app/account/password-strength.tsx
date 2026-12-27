"use client";

import styles from "./account.module.css";

export function PasswordStrength({ password }: { password: string }) {
  // These are local indicators, not a replacement for Django's password validators.
  const longEnough = Array.from(password).length >= 8;
  const notNumeric = !!password && !/^\p{N}+$/u.test(password);
  const varieties = [/\p{Ll}/u, /\p{Lu}/u, /\p{N}/u, /[^\p{L}\p{N}\s]/u].filter((pattern) => pattern.test(password)).length;
  const level = !password ? 0 : !longEnough || !notNumeric ? 1 : Array.from(password).length >= 12 && varieties >= 3 ? 3 : 2;
  const labels = ["Not satisfied", "Not satisfied", "Fair", "Strong"];

  return (
    <div id="password-feedback" className={styles.passwordFeedback}>
      <div
        role="meter"
        aria-label="Estimated password strength"
        aria-valuemin={0}
        aria-valuemax={3}
        aria-valuenow={level}
        aria-valuetext={labels[level]}
        className={styles.strengthTrack}
      >
        <div className={styles.strengthFill} data-level={level} />
      </div>
      <p className={styles.strengthLabel} data-level={level}>{labels[level]}</p>
      <ul className={styles.requirements}>
        <li data-met={longEnough}><span aria-hidden="true">{longEnough ? "✓" : "○"}</span> At least 8 characters</li>
        <li data-met={notNumeric}><span aria-hidden="true">{notNumeric ? "✓" : "○"}</span> Not entirely numeric</li>
      </ul>
    </div>
  );
}
