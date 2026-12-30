"use server";

import { randomBytes } from "node:crypto";
import { revalidatePath } from "next/cache";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import type { AccountError } from "./account-types";
import type { LegalAcceptance } from "./legal-versions";
import { forgetEmail, pendingEmail, rememberEmail, rememberVerificationWatch, type PendingKind } from "./pending-email";

type AccountAction = "google-sign-in" | "sign-in" | "sign-up" | "sign-out" | "verify-email" | "resend-verification" | "forgot-password" | "check-reset" | "reset-password" | "update-name" | "update-avatar" | "reset-learning-progress" | "request-email-change" | "confirm-email-change";

function responseCookie(response: Response, name: string) {
  return response.headers.getSetCookie()
    .find((cookie) => cookie.startsWith(`${name}=`))?.split(";")[0];
}

async function updateSession(action: AccountAction, data: Record<string, FormDataEntryValue | boolean | null>, onSuccess?: (response: Response) => Promise<void>): Promise<AccountError | null> {
  const jar = await cookies();
  const session = jar.get("sessionid");
  const sessionCookie = session ? `sessionid=${session.value}` : "";
  const base = new URL(process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000");
  const csrf = await fetch(new URL("/api/account/csrf/", base), {
    headers: session ? { Cookie: sessionCookie } : undefined,
    cache: "no-store",
  }).catch(() => null);
  if (!csrf?.ok) return { error: "The account service is unavailable. Try again in a moment." };

  const csrfCookie = responseCookie(csrf, "csrftoken");
  const { token }: { token: string } = await csrf.json();
  if (!csrfCookie || !token) return { error: "Could not verify this request. Try again." };

  const response = await fetch(new URL(`/api/account/${action}/`, base), {
    method: "POST",
    headers: {
      Cookie: [sessionCookie, csrfCookie].filter(Boolean).join("; "),
      Origin: base.origin,
      "X-CSRFToken": token,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
    cache: "no-store",
  }).catch(() => null);
  if (!response?.ok) {
    const result: (AccountError & { verification_status_token?: unknown }) | null =
      await response?.json().catch(() => null) ?? null;
    if (result?.error) {
      const { verification_status_token, ...error } = result;
      if (action === "sign-in" && error.code === "email_not_verified") {
        await rememberVerificationWatch(verification_status_token);
      }
      return error;
    }
    return { error: "Could not complete the request. Try again." };
  }

  if (action === "sign-out") {
    jar.delete("sessionid");
  } else if (action === "sign-in" || action === "google-sign-in") {
    const cookie = responseCookie(response, "sessionid");
    const key = cookie?.slice("sessionid=".length);
    if (!key) return { error: "Could not start your session. Try signing in again." };
    jar.set("sessionid", key, {
      httpOnly: true,
      sameSite: "lax",
      secure: process.env.NODE_ENV === "production",
      path: "/",
    });
  }
  await onSuccess?.(response);
  return null;
}

export async function submitCredentials(signUp: boolean, _previous: AccountError | null, form: FormData) {
  const email = form.get("email");
  const error = await updateSession(signUp ? "sign-up" : "sign-in", {
    username: form.get("username"),
    email,
    password: form.get("password"),
    confirm: form.get("confirm"),
    legal_accepted: form.get("legal_accepted") === "on",
    terms_version: form.get("terms_version"),
    privacy_version: form.get("privacy_version"),
  }, async (response) => {
    if (signUp && typeof email === "string") {
      const result = await response.json();
      await rememberEmail("verification", email, result.delivery === "failed");
      await rememberVerificationWatch(result.verification_status_token);
    }
  });
  if (error?.code === "email_not_verified" && typeof email === "string") {
    await rememberEmail("verification", email, error.delivery === "failed");
    redirect("/verify-email");
  }
  if (error) return error;
  if (!signUp) await forgetEmail("verification");
  redirect(signUp ? "/verify-email" : "/profile");
}

export async function signOut() {
  const error = await updateSession("sign-out", {});
  if (error) return error.error;
  redirect("/profile");
}

export async function verifyEmail(token: string, _previous: string | null, _form: FormData) {
  const error = await updateSession("verify-email", { token });
  if (error) return error.error;
  // Another tab in this browser may still be watching this verification.
  await forgetEmail("verification", true);
  redirect("/sign-in?verified=1");
}

export async function resendAccountEmail(kind: PendingKind, _previous: { message: string; resendAt?: number; error?: boolean } | null, _form: FormData) {
  if (kind !== "verification" && kind !== "reset") return { message: "Invalid request.", error: true };
  const pending = await pendingEmail(kind);
  if (!pending) return { message: "Start again to request a new link.", error: true };
  if (Date.now() < pending.resendAt) return { message: "Please wait before requesting another email.", resendAt: pending.resendAt, error: true };
  const error = await updateSession(kind === "verification" ? "resend-verification" : "forgot-password", { email: pending.email });
  if (error) return { message: error.error, error: true };
  const next = await rememberEmail(kind, pending.email);
  return { message: "If eligible, a new link will be sent. Check your inbox and spam folder.", resendAt: next.resendAt };
}

export async function forgotPassword(_previous: AccountError | null, form: FormData) {
  const email = form.get("email");
  if (typeof email !== "string") return { error: "Enter a valid email address." };
  const error = await updateSession("forgot-password", { email });
  if (error) return error;
  await rememberEmail("reset", email);
  redirect("/forgot-password?sent=1");
}

export async function checkResetLink(uid: string, token: string) {
  return updateSession("check-reset", { uid, token });
}

export async function resetPassword(uid: string, token: string, _previous: AccountError | null, form: FormData) {
  const error = await updateSession("reset-password", { uid, token, password: form.get("password"), confirm: form.get("confirm") });
  if (error) return error;
  const jar = await cookies();
  jar.delete("sessionid");
  await forgetEmail("reset");
  await forgetEmail("verification");
  redirect("/sign-in?reset=1");
}


export async function updateProfileName(_previous: { message: string; error?: boolean } | null, form: FormData) {
  const error = await updateSession("update-name", { name: form.get("name") });
  if (error) return { message: error.error, error: true };
  revalidatePath("/", "layout");
  return { message: "Username and @handle saved." };
}

export async function updateProfilePicture(image: string | null) {
  if (image !== null && (typeof image !== "string" || !image || image.length > 524_288)) {
    return { error: true, message: "Choose a smaller picture." };
  }
  const error = await updateSession("update-avatar", image === null ? { remove: true } : { image });
  if (error) return { error: true, message: error.error };
  revalidatePath("/", "layout");
  return { error: false, message: image === null ? "Profile picture removed." : "Profile picture saved." };
}

export async function resetLearningProgress(_previous: { message: string; error?: boolean } | null, form: FormData) {
  const confirmation = form.get("confirmation");
  if (confirmation !== "RESET") return { error: true, message: "Type RESET to confirm." };
  const error = await updateSession("reset-learning-progress", { confirmation });
  if (error) return { error: true, message: error.error };
  // Invalidate dashboard navigation cache, profile, courses and quizzes together.
  revalidatePath("/", "layout");
  return { error: false, message: "Learning progress reset. You can start fresh." };
}

export async function requestEmailChange(_previous: { message: string; error?: boolean } | null, form: FormData) {
  const error = await updateSession("request-email-change", { email: form.get("email"), password: form.get("password") });
  if (error) return { message: error.error, error: true };
  return { message: "Confirmation sent to your new email. Your current login email stays the same until you confirm." };
}

export async function confirmEmailChange(token: string, _previous: string | null, _form: FormData) {
  const error = await updateSession("confirm-email-change", { token });
  if (error) return error.error;
  revalidatePath("/profile");
  redirect("/profile?email-changed=1");
}


const googleNonceCookie = "lms_google_nonce";

export async function beginGoogleSignIn() {
  if (!process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID) return null;
  const nonce = randomBytes(32).toString("hex");
  (await cookies()).set(googleNonceCookie, nonce, {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "strict",
    path: "/",
    maxAge: 600,
  });
  return nonce;
}

export async function submitGoogleSignIn(credential: string, username?: string, password?: string, acceptance?: LegalAcceptance): Promise<AccountError | null> {
  const jar = await cookies();
  const nonce = jar.get(googleNonceCookie)?.value;
  if (!nonce || typeof credential !== "string" || credential.length > 8192) {
    return { error: "Start Google sign-in again.", code: "google_restart" };
  }
  const error = await updateSession("google-sign-in", {
    credential, nonce, username: username ?? null, password: password ?? null,
    legal_accepted: acceptance?.accepted === true,
    terms_version: typeof acceptance?.termsVersion === "string" ? acceptance.termsVersion : null,
    privacy_version: typeof acceptance?.privacyVersion === "string" ? acceptance.privacyVersion : null,
  });
  if (error) return error;
  jar.delete(googleNonceCookie);
  await forgetEmail("verification");
  await forgetEmail("reset");
  return null;
}
