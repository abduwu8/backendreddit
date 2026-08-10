import { MessageSquareText } from "lucide-react";
import Section from "./Section";

interface DiscussionSummaryProps {
  text: string;
}

export default function DiscussionSummary({ text }: DiscussionSummaryProps) {
  return (
    <Section title="Discussion" icon={MessageSquareText}>
      <p className="text-sm leading-relaxed">{text}</p>
    </Section>
  );
}
