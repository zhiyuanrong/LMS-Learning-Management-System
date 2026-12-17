"use client";

import { useEffect, useState, useSyncExternalStore } from "react";
import type { Reply } from "./data";
import { DeletePostButton } from "./delete-post-button";
import { ForumAuthor } from "./forum-author";
import { MessageButton } from "./message-button";
import styles from "./forum.module.css";

type ThreadReply = Reply & { replyingTo?: string };

const initialReplies = 2;
const batchSize = 5;

function subscribeToHash(callback: () => void) {
  window.addEventListener("hashchange", callback);
  return () => window.removeEventListener("hashchange", callback);
}

function ReplyItem({ reply, postId, signedIn }: { reply: ThreadReply; postId: number; signedIn: boolean }) {
  return (
    <>
      <ForumAuthor name={reply.author} date={reply.created_at} />
      <p className={styles.message}>
        {reply.replyingTo && <><span className={styles.mention}>@{reply.replyingTo}</span>{" "}</>}
        {reply.body}
      </p>
      <footer className={styles.threadActions}>
        <MessageButton signedIn={signedIn} postId={postId} parentId={reply.id} />
        {reply.can_delete && <DeletePostButton postId={postId} replyId={reply.id} />}
      </footer>
    </>
  );
}

export function ReplyThread({ comment, replies, postId, signedIn }: {
  comment: Reply;
  replies: ThreadReply[];
  postId: number;
  signedIn: boolean;
}) {
  const [limit, setLimit] = useState(initialReplies);
  const hash = useSyncExternalStore(subscribeToHash, () => window.location.hash, () => "");
  const target = replies.findIndex((reply) => hash === `#reply-${reply.id}`);
  const visible = Math.max(limit, target + 1);
  const left = replies.length - visible;
  const threadId = `thread-${comment.id}`;

  useEffect(() => {
    if (target >= initialReplies) {
      document.getElementById(hash.slice(1))?.scrollIntoView({ block: "nearest" });
    }
  }, [hash, target]);

  return (
    <li id={`reply-${comment.id}`} className={styles.reply}>
      <ReplyItem reply={comment} postId={postId} signedIn={signedIn} />
      {replies.length > 0 && (
        <ol className={styles.threadReplies} id={threadId}>
          {replies.slice(0, visible).map((reply) => (
            <li id={`reply-${reply.id}`} className={`${styles.reply} ${styles.threadReply}`} key={reply.id}>
              <ReplyItem reply={reply} postId={postId} signedIn={signedIn} />
            </li>
          ))}
        </ol>
      )}
      {left > 0 && (
        <button type="button" className={styles.moreReplies} aria-controls={threadId}
          aria-label={`Show ${Math.min(batchSize, left)} more replies to ${comment.author}`}
          onClick={() => setLimit(visible + batchSize)}>
          Show {Math.min(batchSize, left)} more {left === 1 ? "reply" : "replies"}
        </button>
      )}
    </li>
  );
}
