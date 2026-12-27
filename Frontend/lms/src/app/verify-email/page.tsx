import Link from "next/link";
import { Suspense } from "react";
import styles from "../account/account.module.css";
import { VerificationForm } from "./verification-form";

export const metadata = { title: "Verify email | 999 HUB", referrer: "no-referrer" as const };

async function VerificationContent({
  searchParams,
}: {
  searchParams: Promise<{ token?: string | string[] }>;
}) {
  const { token } = await searchParams;
  const verificationToken = typeof token === "string" && token.length <= 2048 ? token : "";
  return (
    <>
      <h1 id="verification-heading">{verificationToken ? "Verify your email" : "Check your email"}</h1>
      <p className={styles.notice}>
        {verificationToken
          ? "Confirm your email address to activate sign-in for your account."
          : "Open the link sent to your email address. Check your spam folder if it doesn’t arrive."}
      </p>
      <VerificationForm token={verificationToken} />
    </>
  );
}

export default function VerifyEmailPage({ searchParams }: { searchParams: Promise<{ token?: string | string[] }> }) {
  return (
    <div className={styles.layout}>
      <section className={styles.formPanel} aria-labelledby="verification-heading">
        <header className={styles.controls}>
          <Link href="/" className={styles.close} aria-label="Close verification">×</Link>
          <Link href="/" className={styles.brand}>999 HUB</Link>
        </header>
        <div className={styles.card}>
          <Suspense fallback={<h1 id="verification-heading">Loading verification…</h1>}>
            <VerificationContent searchParams={searchParams} />
          </Suspense>
          <p className={styles.switch}><Link href="/sign-in">Back to sign in</Link></p>
        </div>
      </section>
      <div className={styles.blankPanel} aria-hidden="true" />
    </div>
  );
}
