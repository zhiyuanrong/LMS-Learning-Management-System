"use client";

import { useEffect, useRef, type ReactNode } from "react";
import { usePathname } from "next/navigation";
import { ForumNotificationsProvider } from "./forum-notifications";
import { AuthShell } from "@/app/account/auth-shell";

const accountRoutes = new Set(["/sign-in", "/sign-up", "/verify-email", "/forgot-password", "/reset-password", "/confirm-email-change"]);

export function SiteFrame({ navigation, children }: { navigation: ReactNode; children: ReactNode }) {
  const pathname = usePathname();
  const isAccountPage = accountRoutes.has(pathname.replace(/\/$/, ""));

  // Account routes omit the navigation, so restore the preference here for every page.
  useEffect(() => {
    const saved = localStorage.getItem("lms-appearance");
    if (saved === "light" || saved === "dark") document.documentElement.dataset.theme = saved;
  }, []);

  const main = useRef<HTMLElement>(null);
  const previousPath = useRef(pathname);

  useEffect(() => {
    if (previousPath.current === pathname) return;
    previousPath.current = pathname;
    const panel = main.current;
    if (!panel || isAccountPage || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    const animation = panel.animate(
      [{ opacity: .86, transform: "translateY(6px)" }, { opacity: 1, transform: "translateY(0)" }],
      { duration: 220, easing: "cubic-bezier(.2, .75, .25, 1)" },
    );
    return () => animation.cancel();
  }, [pathname, isAccountPage]);

  if (isAccountPage) return <main ref={main} className="site-main site-main-account"><AuthShell>{children}</AuthShell></main>;

  return (
    <ForumNotificationsProvider>
      <header className="site-header">{navigation}</header>
      <main ref={main} className="site-main">
        {children}
      </main>
    </ForumNotificationsProvider>
  );
}
