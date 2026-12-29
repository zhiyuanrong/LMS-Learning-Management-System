"use client";

import { DashboardIcon } from "./dashboard-icon";
import Link from "next/link";
import { usePathname } from "next/navigation";

export function SiteNav() {
  const pathname = usePathname();
  const isCourses = pathname === "/courses" || pathname.startsWith("/courses/");

  const isForum = pathname === "/forum" || pathname.startsWith("/forum/");

  return (
    <div className="site-nav-tabs">
      <Link href="/" prefetch={pathname === "/" ? false : "navigation"} aria-current={pathname === "/" ? "page" : undefined}>
        <DashboardIcon name="home" /> Dashboard
      </Link>
      <Link href="/courses" aria-current={isCourses ? (pathname === "/courses" ? "page" : "location") : undefined}>
        <DashboardIcon name="book" /> Courses
      </Link>
      <Link href="/profile" aria-current={pathname === "/profile" ? "page" : undefined}>
        <DashboardIcon name="user" /> Profile
      </Link>
      <Link href="/forum" aria-current={isForum ? (pathname === "/forum" ? "page" : "location") : undefined}>
        <DashboardIcon name="forum" /> Forum
      </Link>
    </div>
  );
}
