import { ExternalLink, Star } from "lucide-react";
import type { BestCommentHighlight } from "../types/reddit";
import Section from "./Section";

interface BestCommentsProps {
  highlights: BestCommentHighlight[];
  onCommentClick?: (commentId: string) => void;
}

export default function BestComments({
  highlights,
  onCommentClick,
}: BestCommentsProps) {
  if (highlights.length === 0) return null;

  return (
    <Section title="Best Comments" icon={Star}>
      <div className="space-y-2">
        {highlights.map(({ comment, reason }) => (
          <button
            key={comment.id}
            type="button"
            onClick={() => onCommentClick?.(comment.id)}
            className="group neo-card w-full cursor-pointer text-left transition-all hover:translate-x-0.5 hover:translate-y-0.5 hover:shadow-none"
          >
            <div className="mb-2 flex items-center justify-between gap-2">
              <span className="text-xs font-bold">u/{comment.author}</span>
              <span className="flex items-center gap-1.5">
                <span className="rounded-base border-2 border-border bg-main px-1.5 py-0.5 text-[11px] font-bold text-main-foreground shadow-shadow">
                  {comment.score} pts
                </span>
                <ExternalLink
                  className="h-3.5 w-3.5 opacity-0 transition group-hover:opacity-100"
                  strokeWidth={2.25}
                />
              </span>
            </div>
            <p className="mb-2 line-clamp-3 text-sm leading-relaxed">{comment.body}</p>
            <p className="text-xs font-medium text-muted">{reason}</p>
          </button>
        ))}
      </div>
    </Section>
  );
}
