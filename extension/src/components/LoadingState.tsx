import { Loader2 } from "lucide-react";
import type { LoadingPhase } from "../types/reddit";
import Alert from "./ui/Alert";

const PHASE_LABELS: Record<LoadingPhase, { title: string; subtitle: string }> = {
  scraping: {
    title: "Reading thread",
    subtitle: "Extracting post and comments",
  },
  indexing: {
    title: "Building knowledge",
    subtitle: "Creating embeddings from comments",
  },
  generating: {
    title: "Generating analysis",
    subtitle: "Summarizing the discussion",
  },
};

interface LoadingStateProps {
  phase?: LoadingPhase;
}

export default function LoadingState({ phase = "generating" }: LoadingStateProps) {
  const labels = PHASE_LABELS[phase];

  return (
    <div className="flex flex-col items-center justify-center gap-4 px-6 py-16">
      <Loader2
        className="h-10 w-10 animate-spin text-foreground"
        strokeWidth={2}
      />
      <Alert
        title={labels.title}
        description={labels.subtitle}
        className="w-full text-left"
      />
    </div>
  );
}
