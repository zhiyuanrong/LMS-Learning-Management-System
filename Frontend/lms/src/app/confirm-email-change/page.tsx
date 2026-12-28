import { privateMetadata } from "@/lib/seo";
import { Suspense } from "react";
import { AuthStage } from "../account/auth-shell";
import styles from "../account/account.module.css";
import { ConfirmEmailForm } from "./confirm-email-form";

export const metadata = { ...privateMetadata, title: "Confirm new email", referrer: "no-referrer" as const };

async function Confirmation({ searchParams }: { searchParams: Promise<{ token?: string | string[] }> }) {
  const { token } = await searchParams;
  return (
    <AuthStage backToSignIn>
      <h1 id="account-heading">Confirm your new email</h1>
      {typeof token === "string" && token.length === 43 ? <>
        <p className={styles.notice}>Confirm to use your new email address for signing in to 999 HUB.</p>
        <ConfirmEmailForm token={token} />
      </> : <p className={styles.notice}>Invalid confirmation link. Request a new link from your profile settings.</p>}
    </AuthStage>
  );
}

export default function ConfirmEmailPage({ searchParams }: { searchParams: Promise<{ token?: string | string[] }> }) {
  return <Suspense fallback={<AuthStage loading><h1 id="account-heading">Loading confirmation…</h1></AuthStage>}><Confirmation searchParams={searchParams} /></Suspense>;
}
