"use client";

import { useActionState, useState } from "react";
import { resetLearningProgress } from "../account/actions";
import styles from "./profile.module.css";

type Result = { message: string; error?: boolean };

function ConfirmReset({ onCancel, onSuccess }: { onCancel: () => void; onSuccess: (message: string) => void }) {
  const [confirmation, setConfirmation] = useState("");
  const [result, action, pending] = useActionState(async (previous: Result | null, form: FormData) => {
    try {
      const next = await resetLearningProgress(previous, form);
      if (!next.error) onSuccess(next.message);
      return next;
    } catch {
      return { error: true, message: "Could not reset your progress. Please try again." };
    }
  }, null);

  return (
    <form action={action} className={styles.settingsForm} id="reset-progress-confirm">
      <p className={styles.meta} id="reset-progress-warning">
        This permanently clears your progress across every course, quiz scores and saved attempts,
        queued quiz submissions, study days, and recent learning activity.
        Your account, profile picture, and forum activity will stay unchanged.
      </p>
      <p className={styles.settingsError}>This cannot be undone.</p>
      <label htmlFor="reset-confirmation">Type RESET to confirm</label>
      <input id="reset-confirmation" name="confirmation" value={confirmation}
        onChange={(event) => setConfirmation(event.target.value)} autoComplete="off"
        spellCheck={false} maxLength={5} required aria-describedby="reset-progress-warning"
        disabled={pending} autoFocus />
      {result?.error && <p className={styles.settingsError} role="alert">{result.message}</p>}
      <div className={styles.settingsActions}>
        <button type="button" className={styles.cancelSetting} onClick={onCancel} disabled={pending}>Cancel</button>
        <button type="submit" className={styles.resetConfirm} disabled={pending || confirmation !== "RESET"}>
          {pending ? "Resetting…" : "Reset all progress"}
        </button>
      </div>
    </form>
  );
}

export function ResetProgressSetting() {
  const [confirming, setConfirming] = useState(false);
  const [notice, setNotice] = useState("");

  return (
    <div className={styles.resetSetting}>
      <div className={styles.resetRow}>
        <div>
          <span className={styles.settingLabel}>Learning progress</span>
          <p className={styles.meta}>Start your courses again from the beginning.</p>
        </div>
        {!confirming && <button type="button" className={styles.resetTrigger}
          aria-expanded={false} onClick={() => { setNotice(""); setConfirming(true); }}>Reset</button>}
      </div>
      {confirming && <ConfirmReset onCancel={() => setConfirming(false)}
        onSuccess={(message) => { setConfirming(false); setNotice(message); }} />}
      {notice && <p className={styles.settingsSuccess} role="status">{notice}</p>}
    </div>
  );
}
