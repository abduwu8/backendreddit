import { ListOrdered } from "lucide-react";
import Section from "./Section";

interface KeyPointsProps {
  points: string[];
}

export default function KeyPoints({ points }: KeyPointsProps) {
  if (points.length === 0) return null;

  return (
    <Section title="Key Points" icon={ListOrdered}>
      <ol className="space-y-2.5">
        {points.map((point, index) => (
          <li key={index} className="flex gap-3 text-sm leading-relaxed">
            <span className="flex h-6 w-6 shrink-0 self-start items-center justify-center rounded-base border-2 border-border bg-main text-[11px] font-bold leading-none text-main-foreground shadow-shadow">
              {index + 1}
            </span>
            <span>{point}</span>
          </li>
        ))}
      </ol>
    </Section>
  );
}
