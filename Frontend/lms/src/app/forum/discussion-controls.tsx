"use client";

import { useActionState, useId, useRef, useState, useTransition } from "react";
import { DashboardIcon } from "@/components/dashboard-icon";
import { editDiscussion, setPinned } from "./actions";
import type { Post } from "./data";
import styles from "./forum.module.css";

export function DiscussionControls({ post, canEdit, canPin }: {
  post: Post;
  canEdit: boolean;
  canPin: boolean;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  const [title, setTitle] = useState(post.title);
  const [body, setBody] = useState(post.body);
  const [pinError, setPinError] = useState<string | null>(null);
  const [pinPending, startPin] = useTransition();
  const [editError, submit, editPending] = useActionState(async (_previous: string | null, form: FormData) => {
    try {
      const error = await editDiscussion(post.id, form);
      if (!error) dialog.current?.close();
      return error;
    } catch {
      return "Could not save your edit.";
    }
  }, null);

  return (
    <>
      {canPin && (
        <button type="button" className={styles.iconAction} aria-pressed={!!post.is_pinned}
          title={post.is_pinned ? "Unpin post" : "Pin post"} aria-label={post.is_pinned ? "Unpin post" : "Pin post"}
          disabled={pinPending} onClick={() => startPin(async () => {
            try { setPinError(await setPinned(post.id, !post.is_pinned)); }
            catch { setPinError("Could not change the pinned status."); }
          })}>
          <DashboardIcon name="pin" />
        </button>
      )}
      {pinError && <span role="alert" className={styles.formError}>{pinError}</span>}
      {canEdit && (
        <>
          <button type="button" className={styles.iconAction} aria-label="Edit post" title="Edit post"
            onClick={() => { setTitle(post.title); setBody(post.body); dialog.current?.showModal(); }}><DashboardIcon name="pencil" /></button>
          <dialog ref={dialog} className={`${styles.messageDialog} ${styles.postDialog}`} aria-labelledby={titleId}>
            <h2 id={titleId}>Edit discussion</h2>
            <form action={submit} className={styles.messageForm}>
              <label>Title<input name="title" required maxLength={200} value={title} onChange={(event) => setTitle(event.target.value)} /></label>
              <label>Message<textarea name="body" required rows={10} value={body} onChange={(event) => setBody(event.target.value)} /></label>
              {editError && <p role="alert" className={styles.formError}>{editError}</p>}
              <div className={styles.dialogActions}>
                <button type="button" className={styles.replyAction} disabled={editPending}
                  onClick={() => dialog.current?.close()}>Cancel</button>
                <button className={styles.primaryAction} disabled={editPending}>{editPending ? "Saving…" : "Save"}</button>
              </div>
            </form>
          </dialog>
        </>
      )}
    </>
  );
}
