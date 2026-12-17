"use client";

import { useEffect, type ReactNode } from "react";
import { DashboardIcon } from "./dashboard-icon";

export function SiteTools({ children }: { children: ReactNode }) {
  useEffect(() => {
    const saved = localStorage.getItem("lms-appearance");
    if (saved === "light" || saved === "dark") document.documentElement.dataset.theme = saved;
  }, []);

  function toggleTheme() {
    const root = document.documentElement;
    const dark = root.dataset.theme === "dark" ||
      (!root.dataset.theme && window.matchMedia("(prefers-color-scheme: dark)").matches);
    const next = dark ? "light" : "dark";
    root.dataset.theme = next;
    localStorage.setItem("lms-appearance", next);
  }

  return (
    <div className="site-tools">
      <span className="site-tool" role="img" aria-label="Notifications placeholder" title="Notifications">
        <DashboardIcon name="bell" />
      </span>
      <button className="site-tool theme-toggle" type="button" onClick={toggleTheme} aria-label="Toggle light or dark mode">
        <span className="theme-moon"><DashboardIcon name="moon" /></span>
        <span className="theme-sun"><DashboardIcon name="sun" /></span>
      </button>
      {children}
    </div>
  );
}
