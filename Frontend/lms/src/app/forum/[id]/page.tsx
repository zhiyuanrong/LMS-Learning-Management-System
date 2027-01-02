import { privateMetadata } from "@/lib/seo";
import Link from "next/link";
import { Suspense } from "react";
import { notFound } from "next/navigation";
import { postTags, type Post, type Reply } from "../data";
import { fetchForum } from "../forum-api";
import { ForumAuthor } from "../forum-author";
import { DeletePostButton } from "../delete-post-button";
import { MessageButton } from "../message-button";
import { ReplyThread } from "../reply-thread";
import { VoteButtons } from "../vote-buttons";
import { DiscussionControls } from "../discussion-controls";
import { DashboardIcon } from "@/components/dashboard-icon";
import styles from "../forum.module.css";

export const metadata = { ...privateMetadata, title: "Discussion" };

function groupReplies(replies: Reply[]) {
  const children = new Map<number | null, Reply[]>();
  const authors = new Map(replies.map((reply) => [reply.id, reply.author]));
  const byTime = (a: Reply, b: Reply) => Date.parse(a.created_at) - Date.parse(b.created_at) || a.id - b.id;

  for (const reply of replies) {
    const key = reply.parent_id;
    const siblings = children.get(key);
    if (siblings) siblings.push(reply);
    else children.set(key, [reply]);
  }

  return (children.get(null) ?? []).sort(byTime).map((comment) => {
    const branch = [...(children.get(comment.id) ?? [])];
    for (let index = 0; index < branch.length; index++) {
      for (const child of children.get(branch[index].id) ?? []) branch.push(child);
    }
    return {
      comment,
      replies: branch.sort(byTime).map((reply) => ({
        ...reply,
        replyingTo: reply.parent_id === null ? undefined : authors.get(reply.parent_id),
      })),
    };
  });
}

type DiscussionProps = {
  params: Promise<{ id: string }>;
  searchParams: Promise<{ reply?: string | string[] }>;
};

async function Discussion({ params, searchParams }: DiscussionProps) {
  const { id } = await params;
  const { reply } = await searchParams;
  const targetReplyId = typeof reply === "string" && /^\d+$/.test(reply) && Number.isSafeInteger(Number(reply))
    ? Number(reply) : undefined;
  if (!/^\d+$/.test(id)) notFound();

  const response = await fetchForum(id);
  if (response?.status === 404) notFound();
  if (!response?.ok) {
    return <p className={styles.empty}>The discussion could not be loaded.</p>;
  }

  const post: Post & { replies: Reply[]; viewer_id: number | null; can_delete?: boolean; can_edit?: boolean; can_pin?: boolean } = await response.json();
  const labels = postTags(post);
  return (
    <>
      <article className={styles.thread}>
        {post.is_pinned && <span className={styles.pinned}><DashboardIcon name="pin" /> Pinned</span>}
        {labels.length > 0 && (
          <div className={styles.postTags}>
            {labels.map((value) => <span key={value} className={styles.tag} data-tag={value}>{value}</span>)}
          </div>
        )}
        <h1>{post.title}</h1>
        <ForumAuthor name={post.author} date={post.created_at} avatarVersion={post.avatar_version} />
        <p className={styles.message}>{post.body}</p>
        <footer className={styles.threadActions}>
          <VoteButtons item={post} postId={post.id} signedIn={post.viewer_id !== null} />
          <MessageButton signedIn={post.viewer_id !== null} postId={post.id} />
          <DiscussionControls post={post} canEdit={!!post.can_edit} canPin={!!post.can_pin} />
          {post.can_delete && <DeletePostButton postId={post.id} />}
        </footer>
      </article>
      <section aria-labelledby="replies-title">
        <h2 id="replies-title">{post.reply_count} {post.reply_count === 1 ? "comment" : "comments"}</h2>
        {post.replies.length > 0 && (
          <ul className={styles.list}>
            {groupReplies(post.replies).map(({ comment, replies }) => (
              <ReplyThread key={comment.id} comment={comment} replies={replies} postId={post.id}
                signedIn={post.viewer_id !== null} targetReplyId={targetReplyId} />
            ))}
          </ul>
        )}
      </section>
    </>
  );
}

export default function DiscussionPage({ params, searchParams }: DiscussionProps) {
  return (
    <div className={styles.discussion}>
      <Link href="/forum">← Forum</Link>
      <Suspense fallback={<p className={styles.empty}>Loading discussion…</p>}>
        <Discussion params={params} searchParams={searchParams} />
      </Suspense>
    </div>
  );
}
