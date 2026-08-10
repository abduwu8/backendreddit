import { useId, useState } from "react";
import type { LucideIcon } from "lucide-react";
import { ChevronDown } from "lucide-react";
import type { ReactNode } from "react";
import { cn } from "../lib/utils";

interface SectionProps {
  title: string;
  icon: LucideIcon;
  children: ReactNode;
}

export default function Section({ title, icon: Icon, children }: SectionProps) {
  const [isOpen, setIsOpen] = useState(false);
  const contentId = useId();

  return (
    <section className="neo-card">
      <div className="flex items-center justify-between gap-2">
        <div className="flex min-w-0 items-center gap-2">
          <span className="inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-base border-2 border-border bg-main shadow-shadow">
            <Icon className="h-3.5 w-3.5 text-main-foreground" strokeWidth={2.25} />
          </span>
          <h2 className="truncate text-sm font-bold tracking-tight text-foreground">{title}</h2>
        </div>
        <button
          type="button"
          onClick={() => setIsOpen((prev) => !prev)}
          aria-expanded={isOpen}
          aria-controls={contentId}
          className="neo-btn-neutral shrink-0 px-2.5 py-1 text-xs"
        >
          {isOpen ? "Close" : "Open"}
          <ChevronDown
            className={cn("h-3.5 w-3.5 transition-transform", isOpen && "rotate-180")}
            strokeWidth={2.25}
          />
        </button>
      </div>
      {isOpen && (
        <div id={contentId} className="animate-fade-in mt-3 border-t-2 border-border pt-3">
          {children}
        </div>
      )}
    </section>
  );
}
