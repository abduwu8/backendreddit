import { Users } from "lucide-react";
import Section from "./Section";

interface CommunityConsensusProps {
  text: string;
}

export default function CommunityConsensus({ text }: CommunityConsensusProps) {
  return (
    <Section title="Consensus" icon={Users}>
      <p className="border-l-4 border-l-main pl-3 text-sm font-medium leading-relaxed">{text}</p>
    </Section>
  );
}
