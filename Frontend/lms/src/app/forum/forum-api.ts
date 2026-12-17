import { cookies } from "next/headers";

export async function fetchForum(id?: string) {
  const session = (await cookies()).get("sessionid");
  const baseUrl = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const path = id ? `/api/forum/posts/${encodeURIComponent(id)}/` : "/api/forum/posts/";
  return fetch(new URL(path, baseUrl), {
    cache: "no-store",
    headers: session ? { Cookie: `sessionid=${session.value}` } : undefined,
  }).catch(() => null);
}
