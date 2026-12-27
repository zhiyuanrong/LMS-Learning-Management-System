import Link from "next/link";
import type { ReactNode } from "react";
import { AccountForm } from "./account-form";
import styles from "./account.module.css";

export function AccountPage({ signUp = false, notice }: { signUp?: boolean; notice?: ReactNode }) {
  return (
    <div className={styles.layout}>
      <section className={styles.formPanel} aria-labelledby="account-heading">
        <header className={styles.controls}>
          <Link href="/" className={styles.close} aria-label={signUp ? "Close sign-up" : "Close sign-in"}>
            <span aria-hidden="true">×</span>
          </Link>
          <Link href="/" className={styles.brand} aria-label="999 HUB dashboard">999 HUB</Link>
        </header>
        <div className={styles.card}>
          <h1 id="account-heading">{signUp ? "Create your account" : "Sign in to 999 HUB"}</h1>
          {notice}
          <AccountForm signUp={signUp} />
        </div>
      </section>
      <div className={styles.blankPanel} aria-hidden="true" />
    </div>
  );
}
