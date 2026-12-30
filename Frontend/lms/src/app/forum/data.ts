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

const dateFormat = new Intl.DateTimeFormat("en-US", {
  dateStyle: "medium",
  timeZone: "America/Los_Angeles",
});

export function formatDate(value: string) {
  return dateFormat.format(new Date(value));
}
