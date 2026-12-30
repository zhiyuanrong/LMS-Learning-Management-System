"use client";

import { useActionState, useState } from "react";
import { DashboardIcon } from "@/components/dashboard-icon";
import { updateProfileName, requestEmailChange } from "../account/actions";
import { UsernameFeedback, useUsernameAvailability, usernameBlocked } from "../account/username-availability";
import styles from "./profile.module.css";
import { ProfilePictureEditor } from "./profile-picture-editor";
import { ResetProgressSetting } from "./reset-progress-setting";

type Field = "name" | "email";
type Result = { message: string; error?: boolean };

function EditSetting({ field, name, username, onCancel, onSaved }: {
  field: Field;
  name: string;
  username: string;
  onCancel: () => void;
  onSaved: (message: string) => void;
}) {
  const isName = field === "name";
  const [value, setValue] = useState(isName ? name : "");
  const availability = useUsernameAvailability(value, true, isName);
  const [result, action, pending] = useActionState(async (previous: Result | null, form: FormData) => {
    const next = await (isName ? updateProfileName : requestEmailChange)(previous, form);
    if (!next.error) onSaved(next.message);
    return { ...next, submittedValue: form.get(field) };
  }, null);

  return (
    <form className={styles.settingsForm} action={action}>
      <label htmlFor={isName ? "display-name" : "new-email"}>{isName ? "Username" : "New email address"}</label>
      <input id={isName ? "display-name" : "new-email"} name={field} type={isName ? "text" : "email"}
        value={value} onChange={(event) => setValue(event.target.value)}
        autoComplete={isName ? "username" : "email"} required maxLength={isName ? 150 : 254}
        placeholder={isName ? undefined : "Enter your new email"} aria-describedby={isName ? "edit-username-feedback" : undefined} autoFocus />
      {isName && <UsernameFeedback id="edit-username-feedback" availability={availability} error={result?.error && result.submittedValue === value ? result.message : undefined} />}
      {!isName && <>
        <label htmlFor="current-password">Current password</label>
        <input id="current-password" name="password" type="password" autoComplete="current-password" required maxLength={256} />
        <p className={styles.meta}>Your current email stays active until you verify the new address.</p>
      </>}
      {!isName && result?.error && <p role="alert" className={styles.settingsError}>{result.message}</p>}
      <div className={styles.settingsActions}>
        <button type="button" className={styles.cancelSetting} onClick={onCancel} disabled={pending}>Cancel</button>
        <button type="submit" disabled={pending || !value.trim() || (isName && (usernameBlocked(availability) || (value.trim() === name && value.trim() === username)))}>
          {pending ? (isName ? "Saving…" : "Sending…") : (isName ? "Save" : "Send confirmation")}
        </button>
      </div>
    </form>
  );
}

export function ProfileSettings({ name, username, maskedEmail, avatarVersion }: { name: string; username: string; maskedEmail: string; avatarVersion?: string | null }) {
  const [editing, setEditing] = useState<Field | null>(null);
  const [notice, setNotice] = useState<{ field: Field; message: string } | null>(null);

  return (
    <section className={styles.panel} aria-labelledby="profile-settings">
      <h2 id="profile-settings">Settings</h2>
      <ProfilePictureEditor name={name} version={avatarVersion} />
      <div className={styles.settingsRows}>
        {([{ field: "name", label: "Name", value: name }, { field: "email", label: "Email", value: maskedEmail }] as const).map(({ field, label, value }) => (
          <div key={field} className={styles.settingItem}>
            <div className={styles.settingRow}>
              <span className={styles.settingLabel}>{label}</span>
              <span className={styles.settingValue}>{value}</span>
              <button type="button" className={styles.editSetting} aria-label={`Edit ${label.toLowerCase()}`}
                aria-expanded={editing === field} disabled={editing !== null}
                onClick={() => { setNotice(null); setEditing(field); }}>
                <DashboardIcon name="pencil" />
              </button>
            </div>
            {editing === field && <EditSetting field={field} name={name} username={username}
              onCancel={() => setEditing(null)}
              onSaved={(message) => { setNotice({ field, message }); setEditing(null); }} />}
            {notice?.field === field && <p role="status" className={styles.settingsSuccess}>{notice.message}</p>}
          </div>
        ))}
      </div>
      <ResetProgressSetting />
    </section>
  );
}
