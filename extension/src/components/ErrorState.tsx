import { AlertCircle, RotateCcw } from "lucide-react";
import Alert from "./ui/Alert";
import Button from "./ui/Button";

interface ErrorStateProps {
  message: string;
  onRetry: () => void;
}

export default function ErrorState({ message, onRetry }: ErrorStateProps) {
  return (
    <div className="flex flex-col items-center justify-center gap-5 px-6 py-16 text-center">
      <Alert
        title="Something went wrong"
        description={message}
        icon={AlertCircle}
        className="w-full text-left"
      />

      <Button onClick={onRetry} className="w-full">
        <RotateCcw className="h-4 w-4" strokeWidth={2.25} />
        Try again
      </Button>
    </div>
  );
}
