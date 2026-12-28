import { privateMetadata } from "@/lib/seo";
import { Suspense } from "react";
import { ForumFeed } from "./forum-feed";
import { fetchForum } from "./forum-api";
import type { Feed } from "./data";

export const metadata = { ...privateMetadata, title: "Forum" };

async function Discussions() {
  const response = await fetchForum();
  if (!response?.ok) {
    return <ForumFeed message="The forum could not be loaded. Try again in a moment." />;
  }

  const feed: Feed = await response.json();
  return <ForumFeed key={feed.viewer_id ?? "guest"} feed={feed} />;
}

export default function ForumPage() {
  return (
    <Suspense fallback={<ForumFeed message="Loading discussions…" />}>
      <Discussions />
    </Suspense>
  );
}
