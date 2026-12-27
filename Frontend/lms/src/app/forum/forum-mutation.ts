import "server-only";
import { cookies } from "next/headers";

export async function forumMutation(path: string, method: "POST" | "PUT" | "DELETE", payload?: object) {
  const session = (await cookies()).get("sessionid");
  if (!session) return { error: "Sign in to continue." };

  const base = new URL(process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000");
  const sessionCookie = `sessionid=${session.value}`;
  const csrf = await fetch(new URL("/api/forum/csrf/", base), {
    headers: { Cookie: sessionCookie },
    cache: "no-store",
  }).catch(() => null);
  if (csrf?.status === 401) return { error: "Your session expired. Sign in to continue." };
  if (!csrf?.ok) return { error: "The forum is unavailable. Try again in a moment." };

  const csrfCookie = csrf.headers.getSetCookie()
    .find((cookie) => cookie.startsWith("csrftoken="))?.split(";")[0];
  const { token }: { token: string } = await csrf.json();
  if (!csrfCookie || !token) return { error: "Could not verify your session. Try again." };

  const response = await fetch(new URL(path, base), {
    method,
    headers: {
      Cookie: `${sessionCookie}; ${csrfCookie}`,
      "X-CSRFToken": token,
      Origin: base.origin,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
    cache: "no-store",
  }).catch(() => null);

  if (response?.status === 401) return { error: "Your session expired. Sign in to continue." };
  if (!response) return { error: "The forum is unavailable. Try again in a moment." };
  return { response };
}
