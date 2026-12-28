import { AccountStatus } from "@/components/account-status";
import { SiteFrame } from "@/components/site-frame";
import { SiteTools } from "@/components/site-tools";
import type { Metadata } from "next";
import { Suspense, type ReactNode } from "react";
import { SiteNav } from "@/components/site-nav";
import Link from "next/link";
import Image from "next/image";
import { SITE_URL, SITE_NAME, SITE_DESCRIPTION, SOCIAL_IMAGE } from "@/lib/seo";
import "./globals.css";
import { Analytics } from "@vercel/analytics/next";
export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: { default: "999 HUB | UCI ICS 31, 32 & 33 Study Hub", template: "%s | 999 HUB" },
  description: SITE_DESCRIPTION,
  applicationName: SITE_NAME,
  openGraph: { type: "website", siteName: SITE_NAME, title: "999 HUB | UCI ICS Study Hub", description: SITE_DESCRIPTION, images: [{ url: SOCIAL_IMAGE, width: 1200, height: 630, alt: SITE_NAME }] },
  twitter: { card: "summary_large_image", title: "999 HUB | UCI ICS Study Hub", description: SITE_DESCRIPTION, images: [SOCIAL_IMAGE] },
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Suspense>
          <SiteFrame navigation={
            <nav className="site-nav" aria-label="Main navigation">
              <Link href="/" className="site-brand"><Image src="/brand/logo-small.png" alt="" width={30} height={30} unoptimized />999 HUB</Link>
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
