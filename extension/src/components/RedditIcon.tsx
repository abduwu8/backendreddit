import { SiReddit } from "react-icons/si";

interface RedditIconProps {
  className?: string;
  size?: number;
}

export default function RedditIcon({ className = "", size = 20 }: RedditIconProps) {
  return (
    <SiReddit
      className={className}
      size={size}
      aria-hidden
    />
  );
}
