import { GitCompare } from "lucide-react";
import Section from "./Section";

interface DisagreementsProps {
  items: string[];
}

export default function Disagreements({ items }: DisagreementsProps) {
  if (items.length === 0) return null;

  return (
    <Section title="Disagreements" icon={GitCompare}>
      <ul className="space-y-2.5">
        {items.map((item) => (
          <li key={item} className="flex gap-2.5 text-sm leading-relaxed">
            <span className="mt-1.5 h-2 w-2 shrink-0 rounded-sm border-2 border-border bg-main shadow-shadow" />
            <span>{item}</span>
          </li>
        ))}
      </ul>
    </Section>
  );
}
