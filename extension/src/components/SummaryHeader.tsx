import { X } from "lucide-react";
import type { PanelStatus } from "../types/reddit";
import RedditIcon from "./RedditIcon";
import Button from "./ui/Button";

interface SummaryHeaderProps {
  status: PanelStatus;
  subreddit?: string;
  threadTitle?: string;
  onClose: () => void;
}

const STATUS_LABELS: Record<PanelStatus, string> = {
  idle: "Ready",
  loading: "Analyzing",
  success: "Done",
  error: "Error",
};

export default function SummaryHeader({
  status,
  subreddit,
  threadTitle,
  onClose,
}: SummaryHeaderProps) {
  return (
    <header className="flex items-center justify-between border-b-2 border-border bg-main px-4 py-3 shadow-shadow">
      <div className="flex min-w-0 items-center gap-3">
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-base border-2 border-border bg-secondary-background shadow-shadow">
          <RedditIcon className="text-[#FF4500]" size={20} />
        </div>
        <div className="min-w-0">
          <h1 className="truncate text-sm font-bold text-main-foreground">
            Thread Intelligence
          </h1>
          {subreddit ? (
            <p className="truncate text-xs font-medium text-main-foreground/80">
              r/{subreddit}
              {threadTitle ? ` · ${threadTitle}` : ""}
            </p>
          ) : (
            <p className="text-xs font-medium text-main-foreground/80">
              {STATUS_LABELS[status]}
            </p>
          )}
        </div>
      </div>

      <Button variant="icon" onClick={onClose} aria-label="Close panel">
        <X className="h-4 w-4" strokeWidth={2.25} />
      </Button>
    </header>
  );
}
