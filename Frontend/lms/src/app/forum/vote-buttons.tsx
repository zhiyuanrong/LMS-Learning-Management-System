"use client";

import Link from "next/link";
import { useOptimistic, useRef, useState, useTransition } from "react";
import { DashboardIcon } from "@/components/dashboard-icon";
import { saveVote } from "./actions";
import type { VoteState, VoteValue } from "./data";
import styles from "./forum.module.css";

export function VoteButtons({ item, postId, replyId = null, signedIn, vertical = false }: {
  item: VoteState;
  postId: number;
  replyId?: number | null;
  signedIn: boolean;
  vertical?: boolean;
}) {
  const [pending, startTransition] = useTransition();
  const inFlight = useRef(false);
  const [error, setError] = useState<string | null>(null);
  const [vote, setVote] = useOptimistic(
    { vote_score: item.vote_score ?? 0, viewer_vote: item.viewer_vote ?? 0 },
    (current, next: VoteValue) => ({
      vote_score: current.vote_score + next - current.viewer_vote,
      viewer_vote: next,
    }),
  );
  const target = replyId === null ? "discussion" : "reply";
  const disabledReason = !signedIn ? "Sign in to vote" : !item.can_vote ? "You cannot vote on your own content" : undefined;

  function choose(direction: -1 | 1) {
    if (inFlight.current || disabledReason) return;
    inFlight.current = true;
    const next = vote.viewer_vote === direction ? 0 : direction;
    setError(null);
    startTransition(async () => {
      setVote(next);
      try {
        setError(await saveVote(postId, replyId, next));
      } catch {
        setError("Could not save your vote. Try again.");
      } finally {
        inFlight.current = false;
      }
    });
  }

  return (
    <div className={styles.voteWidget}>
      <div className={styles.votes} data-vertical={vertical} role="group" aria-label={`Vote on this ${target}`}>
        <button type="button" className={styles.upvote} aria-label={`Upvote ${target}`}
          aria-pressed={vote.viewer_vote === 1} title={disabledReason ?? "Upvote"}
          disabled={pending || !!disabledReason} onClick={() => choose(1)}>
          <DashboardIcon name="upvote" />
        </button>
        <span className={styles.voteScore} aria-live="polite" aria-label={`Net votes: ${vote.vote_score}`}>{vote.vote_score}</span>
        <button type="button" className={styles.downvote} aria-label={`Downvote ${target}`}
          aria-pressed={vote.viewer_vote === -1} title={disabledReason ?? "Downvote"}
          disabled={pending || !!disabledReason} onClick={() => choose(-1)}>
          <DashboardIcon name="downvote" />
        </button>
      </div>
      {!signedIn && !vertical && <Link className={styles.voteSignIn} href="/sign-in">Sign in to vote</Link>}
      {error && <span role="alert" className={styles.voteError}>{error}</span>}
    </div>
  );
}
