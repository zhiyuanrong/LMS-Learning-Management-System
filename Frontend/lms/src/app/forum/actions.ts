"use server";

import { forumMutation } from "./forum-mutation";
import { revalidatePath } from "next/cache";
import type { VoteValue } from "./data";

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
  return { href: isPost ? thread : `${thread}?reply=${id}#reply-${id}` };
}


export async function saveBookmark(postId: number, saved: boolean): Promise<string | null> {
  if (!Number.isSafeInteger(postId) || postId < 1) return "Discussion not found.";
  const result = await forumMutation(`/api/forum/posts/${postId}/bookmark/`, saved ? "PUT" : "DELETE");
  if (!result.response?.ok) return result.error ?? "Could not update your bookmark.";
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


export async function saveVote(postId: number, value: VoteValue): Promise<string | null> {
  if (!Number.isSafeInteger(postId) || postId < 1 ||
      ![-1, 0, 1].includes(value)) return "Invalid vote.";
  const result = await forumMutation(`/api/forum/posts/${postId}/vote/`, "PUT", { value });
  if (!result.response?.ok) {
    const body: { error?: string } | undefined = await result.response?.json().catch(() => undefined);
    return body?.error ?? result.error ?? "Could not save your vote. Try again.";
  }
  revalidatePath("/forum");
  revalidatePath(`/forum/${postId}`);
  return null;
}


async function updateDiscussion(postId: number, endpoint: "pin" | "edit", payload: object): Promise<string | null> {
  if (!Number.isSafeInteger(postId) || postId < 1) return "Discussion not found.";
  const result = await forumMutation(`/api/forum/posts/${postId}/${endpoint}/`, "PUT", payload);
  if (!result.response?.ok) {
    const body: { error?: string } | undefined = await result.response?.json().catch(() => undefined);
    return body?.error ?? result.error ?? "Could not update this discussion.";
  }
  revalidatePath("/forum");
  revalidatePath(`/forum/${postId}`);
  return null;
}

export async function setPinned(postId: number, pinned: boolean) {
  return updateDiscussion(postId, "pin", { pinned });
}

export async function editDiscussion(postId: number, form: FormData) {
  return updateDiscussion(postId, "edit", { title: form.get("title"), body: form.get("body") });
}
