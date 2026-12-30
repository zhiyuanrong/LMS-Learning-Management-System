import Link from "next/link";
import type { ReactNode } from "react";
import styles from "./legal.module.css";

export function LegalPage({ title, effectiveDate, related, children }: {
  title: string;
  effectiveDate: string;
  related: { href: string; label: string };
  children: ReactNode;
}) {
  return (
    <article className={styles.document}>
      <header className={styles.header}>
        <Link href="/sign-in" className={styles.back}>Back to sign in</Link>
        <h1>{title}</h1>
        <p className={styles.date}>Effective date: <time dateTime="2026-12-29">{effectiveDate}</time></p>
      </header>
      <div className={styles.content}>{children}</div>
      <footer className={styles.footer}>
        <Link href={related.href}>{related.label}</Link>
        <Link href="/sign-in">Back to sign in</Link>
      </footer>
    </article>
  );
}
