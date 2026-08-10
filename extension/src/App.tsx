import { useCallback, useEffect, useRef, useState } from "react";
import SummaryPanel from "./components/SummaryPanel";
import { getCurrentThread } from "./content/redditScraper";
import { summarizeThreadViaBackground } from "./utils/messaging";
import { scrollToComment } from "./utils/scrollToComment";
import { getActiveThreadKey, isThreadPage } from "./utils/threadNavigation";
import type {
  LoadingPhase,
  PanelStatus,
  RedditThread,
  ThreadSummary,
} from "./types/reddit";

const NON_THREAD_KEY = "__non_thread__";

function readThreadFromPage(): RedditThread | null {
  if (!isThreadPage()) return null;

  try {
    const scraped = getCurrentThread();
    return scraped.title ? scraped : null;
  } catch {
    return null;
  }
}

export default function App() {
  const [status, setStatus] = useState<PanelStatus>("idle");
  const [loadingPhase, setLoadingPhase] = useState<LoadingPhase>("scraping");
  const [summary, setSummary] = useState<ThreadSummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [thread, setThread] = useState<RedditThread | null>(readThreadFromPage);
  const [canAnalyze, setCanAnalyze] = useState(() => isThreadPage());
  const activeThreadKeyRef = useRef(
    isThreadPage() ? getActiveThreadKey() : NON_THREAD_KEY,
  );
  const analyzedThreadKeyRef = useRef<string | null>(null);

  const resetForNewThread = useCallback((nextThread: RedditThread | null) => {
    setThread(nextThread);
    setStatus("idle");
    setSummary(null);
    setError(null);
    analyzedThreadKeyRef.current = null;
  }, []);

  const syncWithCurrentPage = useCallback(() => {
    const onThread = isThreadPage();
    setCanAnalyze(onThread);

    if (!onThread) {
      if (activeThreadKeyRef.current !== NON_THREAD_KEY) {
        activeThreadKeyRef.current = NON_THREAD_KEY;
        resetForNewThread(null);
      }
      return;
    }

    const currentKey = getActiveThreadKey();
    if (currentKey === activeThreadKeyRef.current) return;

    activeThreadKeyRef.current = currentKey;
    resetForNewThread(readThreadFromPage());
  }, [resetForNewThread]);

  useEffect(() => {
    syncWithCurrentPage();

    const interval = setInterval(syncWithCurrentPage, 500);
    window.addEventListener("rti:thread-changed", syncWithCurrentPage);

    return () => {
      clearInterval(interval);
      window.removeEventListener("rti:thread-changed", syncWithCurrentPage);
    };
  }, [syncWithCurrentPage]);

  const runSummarize = useCallback(async () => {
    syncWithCurrentPage();

    if (!isThreadPage()) {
      return;
    }

    setStatus("loading");
    setLoadingPhase("scraping");
    setError(null);
    setSummary(null);

    try {
      const scrapedThread = getCurrentThread();
      if (!scrapedThread.title) {
        throw new Error(
          "Could not extract thread data from this page. Try refreshing Reddit.",
        );
      }

      const requestThreadKey = getActiveThreadKey();
      activeThreadKeyRef.current = requestThreadKey;
      setThread(scrapedThread);

      setLoadingPhase("indexing");
      await new Promise((r) => setTimeout(r, 0));

      setLoadingPhase("generating");
      const result = await summarizeThreadViaBackground(scrapedThread);

      if (getActiveThreadKey() !== requestThreadKey) {
        resetForNewThread(readThreadFromPage());
        return;
      }

      analyzedThreadKeyRef.current = requestThreadKey;
      setSummary(result);
      setStatus("success");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to analyze thread");
      setStatus("error");
    }
  }, [resetForNewThread, syncWithCurrentPage]);

  const handleClose = useCallback(() => {
    window.dispatchEvent(new CustomEvent("rti:close-panel"));
  }, []);

  const handleCommentClick = useCallback((commentId: string) => {
    scrollToComment(commentId);
  }, []);

  return (
    <SummaryPanel
      status={status}
      loadingPhase={loadingPhase}
      canAnalyze={canAnalyze}
      subreddit={thread?.subreddit}
      threadTitle={thread?.title}
      summary={summary}
      error={error}
      onClose={handleClose}
      onSummarize={runSummarize}
      onRetry={runSummarize}
      onCommentClick={handleCommentClick}
    />
  );
}
