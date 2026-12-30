"use client";

import Link from "next/link";
import { PRIVACY_VERSION, TERMS_VERSION } from "./legal-versions";
import styles from "./account.module.css";

export function LegalAcceptanceLine({ accepted, onChange, disabled }: {
  accepted: boolean;
  onChange: (accepted: boolean) => void;
  disabled?: boolean;
}) {
  return (
    <div className={styles.legalAcceptance}>
      <label>
        <input type="checkbox" name="legal_accepted" checked={accepted} required disabled={disabled}
          onChange={(event) => onChange(event.target.checked)} />
        <span>I confirm I am 18 or older, agree to the <Link href="/terms" target="_blank" rel="noopener noreferrer" prefetch={false}>Terms of Use</Link>, and acknowledge the <Link href="/privacy" target="_blank" rel="noopener noreferrer" prefetch={false}>Privacy Policy</Link>.</span>
      </label>
      <input type="hidden" name="terms_version" value={TERMS_VERSION} />
      <input type="hidden" name="privacy_version" value={PRIVACY_VERSION} />
    </div>
  );
}
