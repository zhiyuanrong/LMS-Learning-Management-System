"use client";

import Link from "next/link";
import { useEffect, useRef, useState, useTransition } from "react";
import { ForumAuthor } from "./forum-author";
import { DashboardIcon } from "@/components/dashboard-icon";
import { postTags, tags, type Feed, type Tag } from "./data";
import { NotificationList, useNotificationRefresh } from "@/components/forum-notifications";
import { MessageButton } from "./message-button";
import { importBookmarks, saveBookmark } from "./actions";
import { VoteButtons } from "./vote-buttons";
import styles from "./forum.module.css";

const sections = [
  { label: "Newest", icon: "clock" },
  { label: "Ranking", icon: "ranking" },
  { label: "Bookmarks", icon: "bookmark" },
  { label: "Notifications", icon: "bell" },
] as const;

export function ForumFeed({ feed, message }: { feed?: Feed; message?: string }) {
  const [section, setSection] = useState<(typeof sections)[number]["label"]>("Newest");
  const refreshNotifications = useNotificationRefresh();
  const [search, setSearch] = useState("");
  const [tag, setTag] = useState<Tag | null>(null);
  const key = feed?.viewer_id != null ? `forum-bookmarks:${feed.viewer_id}` : null;
  const [overrides, setOverrides] = useState<Record<number, boolean>>({});
  const [saving, setSaving] = useState<Set<number>>(new Set());
  const inFlight = useRef(new Set<number>());
  const bookmarks = new Set(feed?.bookmarked_post_ids ?? []);
  for (const [id, saved] of Object.entries(overrides)) {
    if (saved) bookmarks.add(Number(id));
    else bookmarks.delete(Number(id));
  }
  const [bookmarkError, setBookmarkError] = useState<string | null>(null);
  const [pending, startTransition] = useTransition();
  const importedKey = useRef<string | null>(null);

  useEffect(() => {
    if (!key || importedKey.current === key) return;
    importedKey.current = key;
    const saved = localStorage.getItem(key);
    if (!saved) return;
    const ids = saved.split(",").map(Number).filter((id) => Number.isSafeInteger(id) && id > 0);
    if (ids.length === 0) return;
    startTransition(async () => {
      const error = await importBookmarks(ids);
      if (error) setBookmarkError(error);
      else localStorage.removeItem(key);
    });
  }, [key]);

  async function toggleBookmark(id: number) {
    if (inFlight.current.has(id)) return;
    inFlight.current.add(id);
    setSaving(new Set(inFlight.current));
    const previous = bookmarks.has(id);
    setBookmarkError(null);
    setOverrides((current) => ({ ...current, [id]: !previous }));
    try {
      const error = await saveBookmark(id, !previous);
      if (error) throw new Error(error);
    } catch (error) {
      setOverrides((current) => ({ ...current, [id]: previous }));
      setBookmarkError(error instanceof Error ? error.message : "Could not update your bookmark.");
    } finally {
      inFlight.current.delete(id);
      setSaving(new Set(inFlight.current));
    }
  }

  const query = search.trim().toLowerCase();
  const posts = (feed?.posts ?? []).filter((post) =>
    (!tag || postTags(post).includes(tag))
    && (section !== "Bookmarks" || bookmarks.has(post.id))
    && (!query || [post.title, post.body, post.author].some((text) => text.toLowerCase().includes(query))),
  );
  if (section === "Ranking") {
    posts.sort((a, b) => Number(!!b.is_pinned) - Number(!!a.is_pinned) || (b.vote_score ?? 0) - (a.vote_score ?? 0) || b.reply_count - a.reply_count || b.created_at.localeCompare(a.created_at));
  }

  return (
    <div className={styles.layout}>
      <aside className={styles.sidebar} aria-label="Forum navigation">
        <div className={styles.sections}>
          {sections.map(({ label, icon }) => (
            <button key={label} type="button" aria-pressed={section === label} onClick={() => {
              setSection(label);
              if (label === "Notifications") refreshNotifications();
            }}>
              <DashboardIcon name={icon} />
              {label}
            </button>
          ))}
        </div>
        <div className={styles.filterControls} data-hidden={section === "Notifications"} inert={section === "Notifications"}>
          <div className={styles.filters} role="group" aria-label="Filter by tag">
            {tags.map((value) => (
              <button key={value} type="button" aria-pressed={tag === value} onClick={() => setTag(tag === value ? null : value)}>
                {value}
              </button>
            ))}
          </div>
          <input
            className={styles.search}
            type="search"
            aria-label="Search discussions"
            placeholder="Search discussions…"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </div>
      </aside>
      <section className={styles.feed} aria-labelledby="forum-heading">
        <header className={styles.header}>
          <div className={styles.headingRow}>
            <h1 id="forum-heading">Forum</h1>
            {feed && <MessageButton signedIn={feed.viewer_id !== null} />}
          </div>
          {section === "Ranking" && <p>Pinned posts first, then discussions ranked by net votes.</p>}
        </header>
        {bookmarkError && <p role="alert" className={styles.empty}>{bookmarkError}</p>}
        {message ? <p className={styles.empty}>{message}</p> : section === "Notifications" ? (
          <NotificationList variant="feed" />
        ) : posts.length > 0 ? (
          <ul className={styles.list}>
            {posts.map((post) => {
              const labels = postTags(post);
              return (
                <li key={post.id} className={styles.card}>
                  <div className={styles.rail}>
                    <VoteButtons item={post} postId={post.id} signedIn={feed?.viewer_id != null} vertical />
                    <div className={styles.replyCount}>
                      <DashboardIcon name="comment" />
                      <span aria-label={`${post.reply_count} replies`}>{post.reply_count}</span>
                    </div>
                  </div>
                  <div className={styles.cardBody}>
                    {post.is_pinned && <span className={styles.pinned}><DashboardIcon name="pin" /> Pinned</span>}
                    {labels.length > 0 && (
                      <div className={styles.postTags}>
                        {labels.map((value) => <span key={value} className={styles.tag} data-tag={value}>{value}</span>)}
                      </div>
                    )}
                    <h2><Link className={styles.cardLink} href={`/forum/${post.id}`}>{post.title}</Link></h2>
                    <ForumAuthor name={post.author} date={post.created_at} avatarVersion={post.avatar_version} />
                    <p className={styles.excerpt}>{post.body}</p>
                  </div>
                  {key && <button type="button" className={styles.bookmark} aria-label={`Bookmark ${post.title}`}
                    aria-pressed={bookmarks.has(post.id)} disabled={pending || saving.has(post.id)} onClick={() => toggleBookmark(post.id)}>
                    <DashboardIcon name="bookmark" />
                  </button>}
                </li>
              );
            })}
          </ul>
        ) : <p className={styles.empty}>{section === "Bookmarks" ? (key ? "No bookmarked discussions match this view." : "Sign in to save discussions.")
          : query || tag ? "No discussions match your filters." : "No discussions yet."}</p>}
      </section>
    </div>
  );
}
