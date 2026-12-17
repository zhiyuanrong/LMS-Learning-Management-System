"use client";

import { useState, useTransition } from "react";
import { useRouter } from "next/navigation";
import { DashboardIcon } from "@/components/dashboard-icon";
import { deletePost } from "./actions";
import styles from "./forum.module.css";

export function DeletePostButton({ postId, replyId }: { postId: number; replyId?: number }) {
  const isReply = replyId !== undefined;
  const label = isReply ? "Delete reply" : "Delete post";
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [pending, startTransition] = useTransition();

  function confirmDelete() {
    if (!window.confirm(isReply ? "Delete your reply?" : "Delete this post and all its comments?")) return;
    startTransition(async () => {
      const message = await deletePost(postId, replyId);
      if (message) setError(message);
      else if (isReply) router.refresh();
      else router.replace("/forum");
    });
  }

  return (
    <div>
      <button type="button" className={`${styles.iconAction} ${styles.deleteAction}`}
        disabled={pending} aria-label={pending ? "Deleting…" : label} title={label} onClick={confirmDelete}>
        <DashboardIcon name="trash" />
      </button>
      {error && <p className={styles.formError} role="alert">{error}</p>}
    </div>
  );
}
