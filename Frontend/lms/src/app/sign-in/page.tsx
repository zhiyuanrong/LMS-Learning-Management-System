import { privateMetadata } from "@/lib/seo";
import { Suspense } from "react";
import { AccountPage } from "../account/account-page";
import styles from "../account/account.module.css";

export const metadata = { ...privateMetadata, title: "Sign in" };

async function VerifiedNotice({ searchParams }: { searchParams: Promise<{ verified?: string; reset?: string }> }) {
  const { verified, reset } = await searchParams;
  if (reset === "1") return <p role="status" className={styles.notice}>Password updated. Sign in with your new password.</p>;
  return verified === "1" ? <p role="status" className={styles.notice}>Email verified. Sign in to continue.</p> : null;
}

export default function SignInPage({ searchParams }: { searchParams: Promise<{ verified?: string; reset?: string }> }) {
  return <AccountPage notice={<Suspense fallback={null}><VerifiedNotice searchParams={searchParams} /></Suspense>} />;
}
