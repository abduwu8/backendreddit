export interface RedditComment {
  id: string;
  author: string;
  body: string;
  score: number;
  parentId: string | null;
  depth: number;
  createdAt: string;
}

export interface RedditThread {
  id: string;
  subreddit: string;
  title: string;
  author: string;
  body: string;
  url: string;
  score: number;
  commentCount: number;
  comments: RedditComment[];
}

export interface BestCommentHighlight {
  comment: RedditComment;
  reason: string;
}

export interface ThreadSummary {
  summary: string;
  keyPoints: string[];
  discussionSummary: string;
  consensus: string;
  disagreements: string[];
  bestComments: BestCommentHighlight[];
  cached?: boolean;
}

export type PanelStatus = "idle" | "loading" | "success" | "error";
export type LoadingPhase = "scraping" | "indexing" | "generating";

export interface ExtensionMessageMap {
  SUMMARIZE_THREAD: { thread: RedditThread };
  PING: undefined;
}

export type ExtensionMessageType = keyof ExtensionMessageMap;

export interface ExtensionRequest<T extends ExtensionMessageType> {
  type: T;
  payload: ExtensionMessageMap[T];
}

export interface ExtensionResponse<T = unknown> {
  success: boolean;
  data?: T;
  error?: string;
}
