import { Suspense } from "react";
import { AccountPage } from "../account/account-page";
import styles from "../account/account.module.css";

export const metadata = { title: "Sign in | 999 HUB" };

async function VerifiedNotice({ searchParams }: { searchParams: Promise<{ verified?: string }> }) {
  const { verified } = await searchParams;
  return verified === "1" ? <p role="status" className={styles.notice}>Email verified. Sign in to continue.</p> : null;
}

export default function SignInPage({ searchParams }: { searchParams: Promise<{ verified?: string }> }) {
  return <AccountPage notice={<Suspense fallback={null}><VerifiedNotice searchParams={searchParams} /></Suspense>} />;
}
