import { privateMetadata } from "@/lib/seo";
import { Suspense } from "react";
import { AuthStage } from "../account/auth-shell";
import { pendingEmail, pendingVerificationWatch } from "../account/pending-email";
import { ResendForm } from "../account/resend-form";
import styles from "../account/account.module.css";
import { VerificationForm } from "./verification-form";
import { VerificationWatch } from "./verification-watch";

export const metadata = { ...privateMetadata, title: "Verify email", referrer: "no-referrer" as const };

async function VerificationContent({ searchParams }: { searchParams: Promise<{ token?: string | string[] }> }) {
  const { token } = await searchParams;
  const pending = await pendingEmail("verification");
  const verificationToken = typeof token === "string" && token.length <= 2048 ? token : "";
  const watching = !verificationToken && Boolean(await pendingVerificationWatch());
  return (
    <AuthStage key={verificationToken ? "verify-link" : "verify-inbox"} backToSignIn>
      <h1 id="account-heading">{verificationToken ? "Verify your email" : "Check your email"}</h1>
      {verificationToken ? (
        <>
          <p className={styles.notice}>Confirm your email address to activate your account.</p>
          <VerificationForm token={verificationToken} />
        </>
      ) : pending ? (
        <p className={styles.notice}>
          {pending.failed ? "We could not send the verification email to " : "Check the verification email for "}
          <strong className={styles.emailAddress}>{pending.email}</strong>.
          {pending.failed ? " Try resending below." : " Open the link to verify your account. Check your spam folder if it doesn’t arrive."}
        </p>
      ) : <p className={styles.notice}>Sign in or create an account to request a verification email.</p>}
      {watching && <VerificationWatch />}
      {!verificationToken && pending && !watching && (
        <p className={styles.notice}>After verifying, sign in to continue. To restart automatic checking, sign in again.</p>
      )}
      {pending && <ResendForm kind="verification" pending={pending} />}
    </AuthStage>
  );
}

export default function VerifyEmailPage({ searchParams }: { searchParams: Promise<{ token?: string | string[] }> }) {
  return <Suspense fallback={<AuthStage loading><h1 id="account-heading">Loading verification…</h1></AuthStage>}><VerificationContent searchParams={searchParams} /></Suspense>;
}
