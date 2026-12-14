import { SiteTools } from "@/components/site-tools";
import type { Metadata } from "next";
import { Suspense, type ReactNode } from "react";
import { SiteNav } from "@/components/site-nav";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "ICS Learning Hub",
  description: "A learning system for UCI ICS 31, 32, and 33.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="site-header">
          <nav className="site-nav" aria-label="Main navigation">
            <Link href="/" className="site-brand">ICS Learning Hub</Link>
            <Suspense>
              <SiteNav />
            </Suspense>
            <SiteTools />
          </nav>
        </header>
        <main className="site-main">{children}</main>
      </body>
    </html>
  );
}
