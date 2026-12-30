"use client";

import Link from "next/link";
import { useActionState, useEffect, useRef } from "react";
import { useNotificationAccount } from "./forum-notifications";
import { signOut } from "@/app/account/actions";
import { UserAvatar } from "./user-avatar";

export function AccountMenu({ username, avatarVersion }: { username: string | null; avatarVersion?: string | null }) {
  const menu = useRef<HTMLDetailsElement>(null);
  const avatar = useRef<HTMLElement>(null);
  const setNotificationAccount = useNotificationAccount();
  useEffect(() => { setNotificationAccount(username); }, [username, setNotificationAccount]);
  const [error, logOut, pending] = useActionState(async () => {
    setNotificationAccount(null);
    const result = await signOut();
    if (result) setNotificationAccount(username);
    return result;
  }, null);

  useEffect(() => {
    function closeOutside(event: PointerEvent) {
      if (event.target instanceof Node && !menu.current?.contains(event.target)) {
        menu.current?.removeAttribute("open");
      }
    }
    document.addEventListener("pointerdown", closeOutside);
    return () => document.removeEventListener("pointerdown", closeOutside);
  }, []);

  return (
    <>
      <details ref={menu} className="site-account" onKeyDown={(event) => {
        if (event.key === "Escape") {
          menu.current?.removeAttribute("open");
          avatar.current?.focus();
        }
      }}>
        <summary ref={avatar} className={`site-profile-avatar${username ? " site-profile-avatar-user" : ""}`} aria-label="Account options">
          {username && <UserAvatar name={username} version={avatarVersion} className="site-profile-avatar-content" />}
        </summary>
        <div className="site-account-popover">
          {username && <p className="site-account-name">{username}</p>}
          <Link href="/profile" onClick={() => menu.current?.removeAttribute("open")}>Profile</Link>
          {username ? (
            <form action={logOut}>
              <button type="submit" disabled={pending}>{pending ? "Logging out…" : "Log out"}</button>
              {error && <p className="site-account-error" role="alert">{error}</p>}
            </form>
          ) : (
            <Link href="/sign-in" onClick={() => menu.current?.removeAttribute("open")}>Sign in</Link>
          )}
        </div>
      </details>
      {!username && <Link href="/sign-in" className="site-sign-in">Sign in</Link>}
    </>
  );
}
