"use client";

import Link from "next/link";
import { useActionState, useId, useLayoutEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { DashboardIcon } from "@/components/dashboard-icon";
import { submitMessage } from "./actions";
import { tags, type Tag } from "./data";
import styles from "./forum.module.css";

export function MessageButton({
  signedIn,
  postId = null,
  parentId = null,
}: {
  signedIn: boolean;
  postId?: number | null;
  parentId?: number | null;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  const isPost = postId === null;
  const action = isPost ? "Post" : parentId === null ? "Comment" : "Reply";
  const router = useRouter();
  const [body, setBody] = useState("");
  const [title, setTitle] = useState("");
  const tagBar = useRef<HTMLDivElement>(null);
  const tagOrigin = useRef<{ tag: Tag; rect: DOMRect } | null>(null);
  const [selectedTags, setSelectedTags] = useState<Tag[]>([]);

  useLayoutEffect(() => {
    const origin = tagOrigin.current;
    tagOrigin.current = null;
    if (!origin || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    const chip = tagBar.current?.querySelector<HTMLElement>(`[data-tag="${origin.tag}"]`);
    if (!chip) return;
    const destination = chip.getBoundingClientRect();
    const animation = chip.animate([
      { transform: `translate(${origin.rect.left - destination.left}px, ${origin.rect.top - destination.top}px)` },
      { transform: "translate(0, 0)" },
    ], { duration: 240, easing: "ease-out" });
    return () => animation.cancel();
  }, [selectedTags]);

  const [error, submit, pending] = useActionState(async (_previous: string | null, form: FormData) => {
    const result = await submitMessage(postId, parentId, form);
    if ("error" in result) return result.error;

    dialog.current?.close();
    setTitle("");
    setBody("");
    setSelectedTags([]);
    router.push(result.href);
    return null;
  }, null);

  return (
    <>
      <button type="button" className={isPost ? styles.primaryAction : styles.iconAction}
        aria-label={action} title={action}
        onClick={() => dialog.current?.showModal()}>
        {isPost ? action : <DashboardIcon name="comment" />}
      </button>
      <dialog ref={dialog} className={`${styles.messageDialog} ${signedIn && isPost ? styles.postDialog : ""}`} aria-labelledby={titleId}>
        <h2 id={titleId}>{signedIn ? (isPost ? "New discussion" : parentId === null ? "Write a comment" : "Write a reply") : "Sign in required"}</h2>
        {signedIn ? (
          <form action={submit} className={styles.messageForm}>
            {isPost && (
              <>
                <label>Title<input name="title" required maxLength={200} value={title} onChange={(event) => setTitle(event.target.value)} /></label>
                <div className={styles.tagBar} ref={tagBar} aria-live="polite">
                  <span>Tags</span>
                  {selectedTags.length === 0 && <span>No tags selected</span>}
                  {selectedTags.map((tag) => (
                    <span key={tag} data-tag={tag} className={styles.selectedTag}>{tag}</span>
                  ))}
                </div>
                <fieldset className={styles.tagOptions} aria-label="Choose tags">
                  {tags.map((tag) => (
                    <button key={tag} type="button" aria-pressed={selectedTags.includes(tag)} onClick={(event) => {
                      const selected = selectedTags.includes(tag);
                      if (!selected) tagOrigin.current = { tag, rect: event.currentTarget.getBoundingClientRect() };
                      setSelectedTags((current) => selected ? current.filter((value) => value !== tag) : [...current, tag]);
                    }}>
                      {tag}
                    </button>
                  ))}
                </fieldset>
                {selectedTags.map((tag) => <input key={tag} type="hidden" name="tags" value={tag} />)}
              </>
            )}
            <label>Message<textarea name="body" required rows={isPost ? 10 : 5} value={body} onChange={(event) => setBody(event.target.value)} /></label>
            {error && <p role="alert" className={styles.formError}>{error}</p>}
            <div className={styles.dialogActions}>
              <button type="button" className={styles.replyAction} onClick={() => dialog.current?.close()}>Cancel</button>
              <button className={styles.primaryAction} disabled={pending}>{pending ? "Sending…" : action}</button>
            </div>
          </form>
        ) : (
          <>
            <p>You need to <Link href="/sign-in" onClick={() => dialog.current?.close()}>sign in</Link> to {isPost ? "start a discussion" : "reply to this discussion"}.</p>
            <form method="dialog" className={styles.dialogActions}>
              <button className={styles.primaryAction}>Got it</button>
            </form>
          </>
        )}
      </dialog>
    </>
  );
}
