"use client";

import { useEffect, useRef, type ReactNode } from "react";
import { usePathname } from "next/navigation";

export function SiteFrame({ navigation, children }: { navigation: ReactNode; children: ReactNode }) {
  const pathname = usePathname();
  const isAccountPage = pathname === "/sign-in" || pathname === "/sign-up" || pathname === "/verify-email";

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

  return (
    <>
      {!isAccountPage && <header className="site-header">{navigation}</header>}
      <main ref={main} className={isAccountPage ? "site-main site-main-account" : "site-main"}>
        {children}
      </main>
    </>
  );
}
