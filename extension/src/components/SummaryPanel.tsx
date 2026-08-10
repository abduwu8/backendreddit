import { FileText } from "lucide-react";
import type { LoadingPhase, PanelStatus, ThreadSummary } from "../types/reddit";
import SummaryHeader from "./SummaryHeader";
import KeyPoints from "./KeyPoints";
import DiscussionSummary from "./DiscussionSummary";
import CommunityConsensus from "./CommunityConsensus";
import Disagreements from "./Disagreements";
import BestComments from "./BestComments";
import LoadingState from "./LoadingState";
import ErrorState from "./ErrorState";
import EmptyState from "./EmptyState";
import Section from "./Section";
import { PANEL_MAX_HEIGHT, PANEL_WIDTH } from "../utils/constants";

interface SummaryPanelProps {
  status: PanelStatus;
  loadingPhase: LoadingPhase;
  canAnalyze: boolean;
  subreddit?: string;
  threadTitle?: string;
  summary: ThreadSummary | null;
  error: string | null;
  onClose: () => void;
  onSummarize: () => void;
  onRetry: () => void;
  onCommentClick?: (commentId: string) => void;
}

export default function SummaryPanel({
  status,
  loadingPhase,
  canAnalyze,
  subreddit,
  threadTitle,
  summary,
  error,
  onClose,
  onSummarize,
  onRetry,
  onCommentClick,
}: SummaryPanelProps) {
  return (
    <aside
      className="rti-grid-bg animate-slide-in flex flex-col overflow-hidden rounded-base border-2 border-border bg-background shadow-panel"
      style={{ width: PANEL_WIDTH, maxHeight: PANEL_MAX_HEIGHT }}
      role="complementary"
      aria-label="Reddit Thread Intelligence panel"
    >
      <SummaryHeader
        status={status}
        subreddit={subreddit}
        threadTitle={threadTitle}
        onClose={onClose}
      />

      <div className="flex-1 overflow-y-auto">
        {status === "idle" && (
          <EmptyState
            onSummarize={onSummarize}
            loading={false}
            canAnalyze={canAnalyze}
            threadTitle={threadTitle}
          />
        )}

        {status === "loading" && <LoadingState phase={loadingPhase} />}

        {status === "error" && error && (
          <ErrorState message={error} onRetry={onRetry} />
        )}

        {status === "success" && summary && (
          <div className="animate-fade-in space-y-3 p-4">
            <Section title="Summary" icon={FileText}>
              <p className="text-sm leading-relaxed">{summary.summary}</p>
              {summary.cached && (
                <span className="neo-badge mt-3">Cached</span>
              )}
            </Section>

            <KeyPoints points={summary.keyPoints} />
            <DiscussionSummary text={summary.discussionSummary} />
            <CommunityConsensus text={summary.consensus} />
            <Disagreements items={summary.disagreements} />
            <BestComments
              highlights={summary.bestComments}
              onCommentClick={onCommentClick}
            />
          </div>
        )}
      </div>
    </aside>
  );
}
