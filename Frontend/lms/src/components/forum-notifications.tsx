"use client";

import Link from "next/link";
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import { DashboardIcon } from "./dashboard-icon";
import { UserAvatar } from "./user-avatar";
import { formatDate } from "@/app/forum/data";
import styles from "./forum-notifications.module.css";

type Notification = {
  id: number;
  post_id: number;
  reply_id: number;
  post_title: string;
  author: string;
  avatar_version?: string | null;
  body: string;
  created_at: string;
  kind: "comment" | "reply" | "mention";
  read: boolean;
};
type Inbox = { notifications: Notification[]; unread_count: number };
type Status = "loading" | "ready" | "guest" | "error" | "store-error";
const InboxContext = createContext<{
  inbox: Inbox; status: Status; refresh: () => void; setAccount: (name: string | null) => void; markRead: (id: number) => void;
}>({ inbox: { notifications: [], unread_count: 0 }, status: "loading", refresh() {}, setAccount() {}, markRead() {} });

export function ForumNotificationsProvider({ children }: { children: ReactNode }) {
  const [inbox, setInbox] = useState<Inbox>({ notifications: [], unread_count: 0 });
  const [status, setStatus] = useState<Status>("loading");
  const account = useRef<string | null | undefined>(undefined);
  const version = useRef(0);
  const requestedReads = useRef(new Set<number>());
  const refresh = useCallback(async () => {
    if (!account.current || requestedReads.current.size) return;
    const currentVersion = ++version.current;
    try {
      const response = await fetch("/api/forum/notifications", { cache: "no-store" });
      if (currentVersion !== version.current) return;
      if (response.status === 401) {
        setInbox({ notifications: [], unread_count: 0 });
        setStatus("guest");
        return;
      }
      if (!response.ok) {
        const result = await response.json().catch(() => null);
        if (currentVersion === version.current) setStatus(result?.code === "notification_store_unavailable" ? "store-error" : "error");
        return;
      }
      const data: Inbox = await response.json();
      if (currentVersion === version.current && !requestedReads.current.size) {
        setInbox(data);
        setStatus("ready");
      }
    } catch {
      if (currentVersion === version.current) setStatus("error");
    }
  }, []);
  const setAccount = useCallback((name: string | null) => {
    if (account.current === name) return;
    account.current = name;
    version.current++;
    requestedReads.current.clear();
    setInbox({ notifications: [], unread_count: 0 });
    setStatus(name ? "loading" : "guest");
    if (name) void refresh();
  }, [refresh]);
  useEffect(() => {
    const visibleRefresh = () => { if (document.visibilityState === "visible") void refresh(); };
    const timer = setInterval(visibleRefresh, 60_000);
    window.addEventListener("focus", visibleRefresh);
    document.addEventListener("visibilitychange", visibleRefresh);
    return () => {
      clearInterval(timer);
      window.removeEventListener("focus", visibleRefresh);
      document.removeEventListener("visibilitychange", visibleRefresh);
    };
  }, [refresh]);

  const markRead = useCallback(async (id: number) => {
    if (!account.current || requestedReads.current.has(id)) return;
    const owner = account.current;
    version.current++;
    requestedReads.current.add(id);
    setInbox((current) => {
      if (!current.notifications.some((item) => item.id === id && !item.read)) return current;
      return {
        notifications: current.notifications.map((item) => item.id === id ? { ...item, read: true } : item),
        unread_count: Math.max(0, current.unread_count - 1),
      };
    });
    try {
      await fetch("/api/forum/notifications", {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ id }), keepalive: true,
      });
    } catch {
      // The next refresh restores the server state if delivery failed.
    } finally {
      if (account.current === owner) {
        requestedReads.current.delete(id);
        void refresh();
      }
    }
  }, [refresh]);

  return <InboxContext.Provider value={{ inbox, status, refresh, setAccount, markRead }}>{children}</InboxContext.Provider>;
}

export function useNotificationAccount() { return useContext(InboxContext).setAccount; }
export function useNotificationRefresh() { return useContext(InboxContext).refresh; }

export function NotificationList({ onNavigate, variant = "popover" }: { onNavigate?: () => void; variant?: "popover" | "feed" }) {
  const emptyClass = variant === "feed" ? `${styles.empty} ${styles.feedEmpty}` : styles.empty;
  const listClass = variant === "feed" ? `${styles.list} ${styles.feedList}` : styles.list;
  const { inbox, status, refresh, markRead } = useContext(InboxContext);
  if (status === "guest") return <p className={emptyClass}>Sign in to view notifications.</p>;
  if (status === "loading") return <p className={emptyClass}>Loading notifications…</p>;
  if (status === "store-error") return <p className={emptyClass}>Notifications database unavailable. Try again after the server is updated. <button onClick={refresh}>Retry</button></p>;
  if (status === "error") return <p className={emptyClass}>Could not load notifications. <button onClick={refresh}>Retry</button></p>;
  if (!inbox.notifications.length) return <p className={emptyClass}>No comments, replies or mentions yet.</p>;
  return (
    <ul className={listClass}>
      {inbox.notifications.map((item) => (
        <li key={item.id}>
          <Link className={styles.item} data-unread={!item.read}
            href={`/forum/${item.post_id}?reply=${item.reply_id}#reply-${item.reply_id}`} prefetch={false}
            onClick={() => { if (!item.read) void markRead(item.id); onNavigate?.(); }}>
            <span className={styles.avatarSlot}>
              <UserAvatar name={item.author} version={item.avatar_version} className={styles.avatar} />
              {!item.read && <span className={styles.dot} aria-label="Unread" />}
            </span>
            <span className={styles.content}>
              <span><strong>{item.author}</strong> {item.kind === "mention" ? "mentioned you in" : item.kind === "reply" ? "replied to your comment in" : "commented on"} <strong>{item.post_title}</strong></span>
              <span className={styles.preview}>{item.body}</span>
              <time dateTime={item.created_at}>{formatDate(item.created_at)}</time>
            </span>
          </Link>
        </li>
      ))}
    </ul>
  );
}

export function NotificationMenu() {
  const { inbox, refresh } = useContext(InboxContext);
  const menu = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    function close(event: PointerEvent) {
      if (menu.current && !menu.current.contains(event.target as Node)) menu.current.open = false;
    }
    function escape(event: KeyboardEvent) {
      if (event.key === "Escape" && menu.current?.open) {
        menu.current.open = false;
        menu.current.querySelector("summary")?.focus();
      }
    }
    document.addEventListener("pointerdown", close);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener("pointerdown", close);
      document.removeEventListener("keydown", escape);
    };
  }, []);
  return (
    <details ref={menu} className={styles.menu} onToggle={() => { if (menu.current?.open) refresh(); }}>
      <summary className="site-tool" aria-label={`Notifications, ${inbox.unread_count} unread`}>
        <DashboardIcon name="bell" />
        {inbox.unread_count > 0 && <span className={styles.badge}>{inbox.unread_count > 99 ? "99+" : inbox.unread_count}</span>}
      </summary>
      <div className={styles.popover}>
        <h2>Notifications</h2>
        <NotificationList onNavigate={() => { if (menu.current) menu.current.open = false; }} />
      </div>
    </details>
  );
}
