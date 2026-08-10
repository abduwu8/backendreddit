import type { RedditComment, RedditThread } from "../types/reddit";

function parseScore(raw: string | null | undefined): number {
  if (!raw) return 0;
  const cleaned = raw.replace(/[^\d.km]/gi, "").toLowerCase();
  if (cleaned.endsWith("k")) return Math.round(parseFloat(cleaned) * 1000);
  if (cleaned.endsWith("m")) return Math.round(parseFloat(cleaned) * 1_000_000);
  return parseInt(cleaned, 10) || 0;
}

function extractThreadIdFromUrl(): string {
  const match = location.pathname.match(/\/comments\/([^/]+)/);
  return match?.[1] ?? `thread-${Date.now()}`;
}

function extractSubredditFromUrl(): string {
  const match = location.pathname.match(/\/r\/([^/]+)/);
  return match?.[1] ?? "unknown";
}

function isOldReddit(): boolean {
  return location.hostname === "old.reddit.com";
}

function extractPostNewReddit(): Omit<RedditThread, "comments"> {
  const postEl = document.querySelector("shreddit-post");
  const title =
    postEl?.getAttribute("post-title") ??
    document.querySelector("h1")?.textContent?.trim() ??
    document.title.replace(/ : .*$/, "");

  const body =
    document.querySelector('[slot="text-body"]')?.textContent?.trim() ??
    document.querySelector(".md")?.textContent?.trim() ??
    "";

  return {
    id: postEl?.getAttribute("id") ?? extractThreadIdFromUrl(),
    subreddit:
      postEl?.getAttribute("subreddit-prefixed-name")?.replace("r/", "") ??
      extractSubredditFromUrl(),
    title,
    author: postEl?.getAttribute("author") ?? "unknown",
    body,
    url: location.href.split("?")[0],
    score: parseScore(postEl?.getAttribute("score") ?? "0"),
    commentCount: parseInt(
      postEl?.getAttribute("comment-count") ?? "0",
      10,
    ),
  };
}

function extractPostOldReddit(): Omit<RedditThread, "comments"> {
  const postEl = document.querySelector(".thing.link");
  const titleEl = postEl?.querySelector("a.title");

  return {
    id: postEl?.getAttribute("data-fullname") ?? extractThreadIdFromUrl(),
    subreddit:
      postEl?.getAttribute("data-subreddit") ?? extractSubredditFromUrl(),
    title: titleEl?.textContent?.trim() ?? document.title,
    author: postEl?.getAttribute("data-author") ?? "unknown",
    body:
      document.querySelector(".expando .usertext-body")?.textContent?.trim() ??
      "",
    url: location.href.split("?")[0],
    score: parseInt(postEl?.getAttribute("data-score") ?? "0", 10),
    commentCount: parseInt(
      document.querySelector(".comments")?.textContent?.replace(/\D/g, "") ??
        "0",
      10,
    ),
  };
}

function extractCommentsNewReddit(): RedditComment[] {
  const comments: RedditComment[] = [];

  document.querySelectorAll("shreddit-comment").forEach((el, index) => {
    const node = el as HTMLElement;
    const body =
      node.querySelector('[slot="comment"]')?.textContent?.trim() ??
      node.textContent?.trim() ??
      "";

    if (!body) return;

    comments.push({
      id: node.getAttribute("thingid") ?? node.getAttribute("id") ?? `c-${index}`,
      author: node.getAttribute("author") ?? "unknown",
      body,
      score: parseScore(node.getAttribute("score") ?? "0"),
      parentId: node.getAttribute("parentid"),
      depth: parseInt(node.getAttribute("depth") ?? "0", 10),
      createdAt:
        node.getAttribute("created-timestamp") ?? new Date().toISOString(),
    });
  });

  return comments;
}

function extractCommentsOldReddit(): RedditComment[] {
  const comments: RedditComment[] = [];

  document.querySelectorAll(".comment .thing.comment").forEach((el, index) => {
    const node = el as HTMLElement;
    const body =
      node.querySelector(".usertext-body")?.textContent?.trim() ?? "";

    if (!body) return;

    comments.push({
      id: node.getAttribute("data-fullname") ?? `c-${index}`,
      author: node.getAttribute("data-author") ?? "unknown",
      body,
      score: parseInt(node.getAttribute("data-score") ?? "0", 10),
      parentId: node.getAttribute("data-parent"),
      depth: (node.className.match(/depth-(\d+)/) ?? [])[1]
        ? parseInt((node.className.match(/depth-(\d+)/) ?? ["", "0"])[1], 10)
        : 0,
      createdAt: new Date().toISOString(),
    });
  });

  return comments;
}

/** Extract the post metadata from the current Reddit thread page. */
export function extractPost(): Omit<RedditThread, "comments"> {
  return isOldReddit() ? extractPostOldReddit() : extractPostNewReddit();
}

/** Extract visible comments from the current Reddit thread page. */
export function extractComments(): RedditComment[] {
  return isOldReddit()
    ? extractCommentsOldReddit()
    : extractCommentsNewReddit();
}

/** Build a full RedditThread object from the current page DOM. */
export function getCurrentThread(): RedditThread {
  const post = extractPost();
  const comments = extractComments();

  return {
    ...post,
    commentCount: post.commentCount || comments.length,
    comments,
  };
}
