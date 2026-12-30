export const tags = ["ICS31", "ICS32", "ICS33", "General"] as const;
export type Tag = (typeof tags)[number];

export type VoteValue = -1 | 0 | 1;
export type VoteState = {
  vote_score: number;
  viewer_vote: VoteValue;
  can_vote: boolean;
};

export type Post = VoteState & {
  id: number;
  title: string;
  body: string;
  tags?: Tag[];
  tag?: Tag | null;
  author: string;
  avatar_version?: string | null;
  created_at: string;
  reply_count: number;
  is_pinned?: boolean;
};

export function postTags(post: Post): Tag[] {
  return Array.isArray(post.tags) ? post.tags : post.tag ? [post.tag] : [];
}

export type Reply = {
  id: number;
  post_id: number;
  parent_id: number | null;
  can_delete?: boolean;
  body: string;
  author: string;
  avatar_version?: string | null;
  created_at: string;
};

export type Feed = {
  viewer_id: number | null;
  posts: Post[];
  bookmarked_post_ids: number[];
  notifications: (Reply & { post_title: string })[];
};

// Keep one campus timezone across both server- and client-rendered pages.
// The suffix automatically switches between PST and PDT when appropriate.
const dateFormat = new Intl.DateTimeFormat("en-US", {
  month: "short", day: "numeric", year: "numeric",
  timeZone: "America/Los_Angeles",
});
const timeFormat = new Intl.DateTimeFormat("en-US", {
  hour: "2-digit", minute: "2-digit", hourCycle: "h23",
  timeZone: "America/Los_Angeles", timeZoneName: "short",
});

export function formatDate(value: string) {
  const date = new Date(value);
  return `${dateFormat.format(date)} · ${timeFormat.format(date)}`;
}
