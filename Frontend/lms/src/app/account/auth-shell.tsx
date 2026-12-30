import Link from "next/link";
import Image from "next/image";
import type { ReactNode } from "react";
import styles from "./account.module.css";
import { LiquidArt } from "./liquid-art";

// SiteFrame keeps this mounted while moving between authentication routes.
export function AuthShell({ children }: { children: ReactNode }) {
  return (
    <div className={styles.layout}>
      <section className={styles.formPanel} aria-labelledby="account-heading">
        <header className={styles.controls}>
          <Link href="/" className={styles.close} aria-label="Close authentication">×</Link>
          <Link href="/" className={styles.brand} aria-label="999 HUB dashboard"><Image src="/brand/logo-small.png" alt="" width={30} height={30} unoptimized />999 HUB</Link>
        </header>
        <div className={styles.card}>{children}</div>
        <footer className={styles.legalFooter}>
          <nav aria-label="Legal information">
            <Link href="/privacy" target="_blank" rel="noopener noreferrer" prefetch={false} aria-label="Privacy Policy (opens in a new tab)">Privacy Policy</Link>
            <span aria-hidden="true">·</span>
            <Link href="/terms" target="_blank" rel="noopener noreferrer" prefetch={false} aria-label="Terms of Use (opens in a new tab)">Terms of Use</Link>
          </nav>
        </footer>
      </section>
      <div className={styles.artPanel} aria-hidden="true"><LiquidArt /></div>
    </div>
  );
}

// A stage mounts afresh on navigation, but the shared shell stays still.
export function AuthStage({ children, backToSignIn = false, loading = false }: {
  children: ReactNode;
  backToSignIn?: boolean;
  loading?: boolean;
}) {
  return (
    <div className={loading ? styles.stageLoading : styles.stage} aria-busy={loading || undefined}>
      {children}
      {backToSignIn && <p className={styles.switch}><Link href="/sign-in">Back to sign in</Link></p>}
    </div>
  );
}
