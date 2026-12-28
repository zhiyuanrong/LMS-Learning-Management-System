import { privateMetadata } from "@/lib/seo";
import { Suspense } from "react";
import Link from "next/link";
import { AuthStage } from "../account/auth-shell";
import { checkResetLink } from "../account/actions";
import { ResetForm } from "./reset-form";
import styles from "../account/account.module.css";

export const metadata = { ...privateMetadata, title: "Reset password", referrer: "no-referrer" as const };

async function ResetContent({ searchParams }: { searchParams: Promise<{ uid?: string; token?: string }> }) {
  const { uid, token } = await searchParams;
  const error = typeof uid === "string" && typeof token === "string" && uid.length <= 19 && token.length <= 128
    ? await checkResetLink(uid, token)
    : { error: "This password reset link is invalid or has expired." };
  if (error || typeof uid !== "string" || typeof token !== "string") return (
    <AuthStage key="reset-invalid" backToSignIn>
      <h1 id="account-heading">Unable to reset password</h1>
      <p className={styles.notice}>{error?.error}</p>
      <p className={styles.switch}><Link href="/forgot-password">Request a new link</Link></p>
    </AuthStage>
  );
  return (
    <AuthStage key="reset-new-password" backToSignIn>
      <h1 id="account-heading">Set a new password</h1>
      <p className={styles.notice}>Your reset link is verified. Choose a password different from your current one.</p>
      <ResetForm uid={uid} token={token} />
    </AuthStage>
  );
}

export default function ResetPasswordPage({ searchParams }: { searchParams: Promise<{ uid?: string; token?: string }> }) {
  return <Suspense fallback={<AuthStage loading><h1 id="account-heading">Checking your link…</h1></AuthStage>}><ResetContent searchParams={searchParams} /></Suspense>;
}
