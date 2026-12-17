"use server";

import { cookies } from "next/headers";
import { revalidatePath } from "next/cache";

async function forumMutation(path: string, method: "POST" | "PUT" | "DELETE", payload?: object) {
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

export async function submitMessage(
  postId: number | null,
  parentId: number | null,
  form: FormData,
): Promise<{ href: string } | { error: string }> {
  const isPost = postId === null;
  const path = isPost ? "/api/forum/posts/" : `/api/forum/posts/${postId}/replies/`;
  const payload = isPost
    ? { title: form.get("title"), body: form.get("body"), tags: form.getAll("tags") }
    : { body: form.get("body"), parent_id: parentId };
  const result = await forumMutation(path, "POST", payload);
  if ("error" in result) return { error: result.error ?? "Could not send your message." };
  const { response } = result;

  if (response.status === 400) {
    const { error }: { error: string } = await response.json();
    return { error };
  }
  if (!response?.ok) return { error: "Could not send your message. Try again." };

  const { id }: { id: number } = await response.json();
  const thread = `/forum/${postId ?? id}`;
  revalidatePath("/forum");
  revalidatePath(thread);
  return { href: isPost ? thread : `${thread}#reply-${id}` };
}


export async function saveBookmark(postId: number, saved: boolean): Promise<string | null> {
  if (!Number.isSafeInteger(postId) || postId < 1) return "Discussion not found.";
  const result = await forumMutation(`/api/forum/posts/${postId}/bookmark/`, saved ? "PUT" : "DELETE");
  if (!result.response?.ok) return result.error ?? "Could not update your bookmark.";
  revalidatePath("/forum");
  return null;
}

export async function importBookmarks(postIds: number[]): Promise<string | null> {
  for (let index = 0; index < postIds.length; index += 200) {
    const result = await forumMutation("/api/forum/bookmarks/import/", "POST", {
      post_ids: postIds.slice(index, index + 200),
    });
    if (!result.response?.ok) return result.error ?? "Could not move your saved bookmarks.";
  }
  revalidatePath("/forum");
  return null;
}


export async function deletePost(postId: number, replyId?: number): Promise<string | null> {
  if (!Number.isSafeInteger(postId) || postId < 1) return "Post not found.";
  if (replyId !== undefined && (!Number.isSafeInteger(replyId) || replyId < 1)) return "Reply not found.";
  const path = `/api/forum/posts/${postId}/`;
  const result = await forumMutation(replyId === undefined ? path : `${path}replies/${replyId}/`, "DELETE");
  if (!result.response?.ok) {
    const body: { error?: string } | undefined = await result.response?.json().catch(() => undefined);
    return body?.error ?? result.error ?? "Could not delete this item. Try again.";
  }
  revalidatePath("/forum");
  revalidatePath(`/forum/${postId}`);
  return null;
}
