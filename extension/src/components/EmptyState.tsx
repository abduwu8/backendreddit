import { ArrowRight, Sparkles } from "lucide-react";
import RedditIcon from "./RedditIcon";
import Alert from "./ui/Alert";
import Button from "./ui/Button";

interface EmptyStateProps {
  onSummarize: () => void;
  loading: boolean;
  canAnalyze: boolean;
  threadTitle?: string;
}

export default function EmptyState({
  onSummarize,
  loading,
  canAnalyze,
  threadTitle,
}: EmptyStateProps) {
  if (!canAnalyze) {
    return (
      <div className="flex flex-col items-center justify-center gap-5 px-6 py-16 text-center">
        <div className="flex h-16 w-16 items-center justify-center rounded-base border-2 border-border bg-secondary-background shadow-shadow">
          <RedditIcon className="text-[#FF4500]" size={32} />
        </div>

        <Alert
          title="Open a thread to analyze"
          description="Navigate to a Reddit post with comments, then come back here to generate a summary."
          icon={ArrowRight}
          className="w-full text-left"
        />
      </div>
    );
  }

  return (
    <div className="flex flex-col items-center justify-center gap-5 px-6 py-16 text-center">
      <div className="flex h-16 w-16 items-center justify-center rounded-base border-2 border-border bg-secondary-background shadow-shadow">
        <RedditIcon className="text-[#FF4500]" size={32} />
      </div>

      <Alert
        title={threadTitle ? "New thread detected" : "Analyze this thread"}
        description={
          threadTitle
            ? `"${threadTitle}" — analyze it to get a summary of the discussion.`
            : "Index comments and generate a concise summary of what people are discussing."
        }
        icon={Sparkles}
        className="w-full text-left"
      />

      <Button onClick={onSummarize} disabled={loading} className="w-full">
        {loading ? "Starting…" : "Analyze Thread"}
      </Button>
    </div>
  );
}
