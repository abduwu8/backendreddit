import type { LucideIcon } from "lucide-react";
import type { ReactNode } from "react";
import { cn } from "../../lib/utils";

interface AlertProps {
  title: string;
  description?: string;
  icon?: LucideIcon;
  className?: string;
  children?: ReactNode;
}

export default function Alert({
  title,
  description,
  icon: Icon,
  className,
  children,
}: AlertProps) {
  return (
    <div className={cn("neo-alert grid gap-1", Icon && "grid-cols-[auto_1fr] gap-x-3", className)}>
      {Icon && <Icon className="mt-0.5 h-4 w-4 shrink-0" strokeWidth={2} />}
      <div>
        <p className="font-semibold leading-snug">{title}</p>
        {description && (
          <p className="mt-0.5 text-sm leading-relaxed opacity-90">{description}</p>
        )}
        {children}
      </div>
    </div>
  );
}
