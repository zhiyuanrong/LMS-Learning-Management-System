import type { ReactNode } from "react";
import type { Metadata } from "next";
import "./globals.css";
import Link from "next/link";
export const metadata: Metadata = {
  title: "ICS Learning Hub",
  description: "A learning system for UCI ICS 31, 32, and 33.",
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
     <html lang="en">
      <body className="hero-background">
      <nav className="nav" aria-label="Main navigation">
        <Link href="/">Dashboard</Link>
        <Link href="/courses">Courses</Link>
        <Link href="/profile">My Profile</Link>
      </nav>
      {children}
    </body>
  </html>
  );
}

