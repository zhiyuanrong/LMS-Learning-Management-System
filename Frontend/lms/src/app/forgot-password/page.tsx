import { privateMetadata } from "@/lib/seo";
import { Suspense } from "react";
import Link from "next/link";
import { AuthStage } from "../account/auth-shell";
import { pendingEmail } from "../account/pending-email";
import { ResendForm } from "../account/resend-form";
import styles from "../account/account.module.css";
import { ForgotForm } from "./forgot-form";

export const metadata = { ...privateMetadata, title: "Forgot password" };

async function ForgotContent({ searchParams }: { searchParams: Promise<{ sent?: string }> }) {
  const { sent } = await searchParams;
  const pending = sent === "1" ? await pendingEmail("reset") : null;
  return pending ? (
    <AuthStage key="reset-email-sent" backToSignIn>
      <h1 id="account-heading">Check your email</h1>
      <p className={styles.notice}>If an account exists for <strong className={styles.emailAddress}>{pending.email}</strong>, you’ll receive a link to reset your password. Check your spam folder too.</p>
      <ResendForm kind="reset" pending={pending} />
      <p className={styles.switch}><Link href="/forgot-password">Use a different email</Link></p>
    </AuthStage>
  ) : (
    <AuthStage key="reset-email-entry" backToSignIn>
      <h1 id="account-heading">Forgot your password?</h1>
      <p className={styles.notice}>Enter your account email and we’ll send you a password reset link.</p>
      <ForgotForm />
    </AuthStage>
  );
}

export default function ForgotPasswordPage({ searchParams }: { searchParams: Promise<{ sent?: string }> }) {
  return <Suspense fallback={<AuthStage loading><h1 id="account-heading">Loading…</h1></AuthStage>}><ForgotContent searchParams={searchParams} /></Suspense>;
}
