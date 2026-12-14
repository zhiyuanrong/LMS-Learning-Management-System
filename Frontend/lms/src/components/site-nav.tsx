"use client";

import { DashboardIcon } from "./dashboard-icon";
import Link from "next/link";
import { usePathname } from "next/navigation";

export function SiteNav() {
  const pathname = usePathname();
  const isCourses = pathname === "/courses" || pathname.startsWith("/courses/");

  return (
    <div className="site-nav-tabs">
      <Link href="/" aria-current={pathname === "/" ? "page" : undefined}>
        <DashboardIcon name="home" /> Dashboard
      </Link>
      <Link href="/courses" aria-current={isCourses ? (pathname === "/courses" ? "page" : "location") : undefined}>
        <DashboardIcon name="book" /> Courses
      </Link>
      <span aria-disabled="true"><DashboardIcon name="user" /> Profile</span>
      <span aria-disabled="true"><DashboardIcon name="forum" /> Forum</span>
    </div>
  );
}
