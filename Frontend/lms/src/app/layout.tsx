import { AccountStatus } from "@/components/account-status";
import { SiteFrame } from "@/components/site-frame";
import { SiteTools } from "@/components/site-tools";
import type { Metadata } from "next";
import { Suspense, type ReactNode } from "react";
import { SiteNav } from "@/components/site-nav";
import Link from "next/link";
import "./globals.css";
import { Analytics } from "@vercel/analytics/next";
export const metadata: Metadata = {
  title: "ICS Learning Hub",
  description: "A learning system for UCI ICS 31, 32, and 33.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Suspense>
          <SiteFrame navigation={
            <nav className="site-nav" aria-label="Main navigation">
              <Link href="/" className="site-brand">999 HUB</Link>
              <SiteNav />
              <SiteTools>
                <Suspense><AccountStatus /></Suspense>
              </SiteTools>
            </nav>
          }>
            {children}
          </SiteFrame>
        </Suspense>
        <Analytics />
      </body>
    </html>
  );
}
