import { cookies } from "next/headers";

export type PendingKind = "verification" | "reset";
export type PendingEmail = { email: string; resendAt: number; failed?: boolean };

const cookieName = (kind: PendingKind) => `lms-pending-${kind}`;

export async function pendingEmail(kind: PendingKind): Promise<PendingEmail | null> {
  const value = (await cookies()).get(cookieName(kind))?.value;
  if (!value) return null;
  try {
    const data = JSON.parse(value) as PendingEmail;
    if (typeof data.email !== "string" || !data.email || data.email.length > 254 ||
        typeof data.resendAt !== "number" || !Number.isFinite(data.resendAt)) return null;
    return data;
  } catch {
    return null;
  }
}

// This cookie is only for email display and resend UX, never authorization.
export async function rememberEmail(kind: PendingKind, email: string, failed = false) {
  const pending = { email: email.trim().toLowerCase(), resendAt: Date.now() + 60_000, failed };
  (await cookies()).set(cookieName(kind), JSON.stringify(pending), {
    httpOnly: true, sameSite: "lax", secure: process.env.NODE_ENV === "production",
    path: "/", maxAge: 24 * 60 * 60,
  });
  return pending;
}

export async function forgetEmail(kind: PendingKind) {
  (await cookies()).delete(cookieName(kind));
}
