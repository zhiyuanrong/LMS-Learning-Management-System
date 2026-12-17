"use server";

import { cookies } from "next/headers";
import { redirect } from "next/navigation";

type AccountAction = "sign-in" | "sign-up" | "sign-out";

function responseCookie(response: Response, name: string) {
  return response.headers.getSetCookie()
    .find((cookie) => cookie.startsWith(`${name}=`))?.split(";")[0];
}

async function updateSession(action: AccountAction, data: Record<string, FormDataEntryValue | null>) {
  const jar = await cookies();
  const session = jar.get("sessionid");
  const sessionCookie = session ? `sessionid=${session.value}` : "";
  const base = new URL(process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000");
  const csrf = await fetch(new URL("/api/account/csrf/", base), {
    headers: session ? { Cookie: sessionCookie } : undefined,
    cache: "no-store",
  }).catch(() => null);
  if (!csrf?.ok) return "The account service is unavailable. Try again in a moment.";

  const csrfCookie = responseCookie(csrf, "csrftoken");
  const { token }: { token: string } = await csrf.json();
  if (!csrfCookie || !token) return "Could not verify this request. Try again.";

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
    const result: { error?: string } | null = await response?.json().catch(() => null) ?? null;
    return result?.error ?? "Could not complete the request. Try again.";
  }

  if (action === "sign-out") {
    jar.delete("sessionid");
  } else {
    const cookie = responseCookie(response, "sessionid");
    const key = cookie?.slice("sessionid=".length);
    if (!key) return "Could not start your session. Try signing in again.";
    jar.set("sessionid", key, {
      httpOnly: true,
      sameSite: "lax",
      secure: process.env.NODE_ENV === "production",
      path: "/",
    });
  }
  return null;
}

export async function submitCredentials(signUp: boolean, _previous: string | null, form: FormData) {
  const error = await updateSession(signUp ? "sign-up" : "sign-in", {
    username: form.get("username"),
    email: form.get("email"),
    password: form.get("password"),
    confirm: form.get("confirm"),
  });
  if (error) return error;
  redirect("/profile");
}

export async function signOut() {
  const error = await updateSession("sign-out", {});
  if (error) return error;
  redirect("/profile");
}
