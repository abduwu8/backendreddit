export function getExtensionLogoUrl(displaySize = 20): string {
  const iconSize = displaySize <= 20 ? 16 : displaySize <= 36 ? 48 : 128;
  return chrome.runtime.getURL(`icons/icon${iconSize}.png`);
}

interface ExtensionLogoProps {
  className?: string;
  size?: number;
}

export default function ExtensionLogo({ className = "", size = 20 }: ExtensionLogoProps) {
  return (
    <img
      src={getExtensionLogoUrl(size)}
      alt=""
      width={size}
      height={size}
      className={className}
      aria-hidden
    />
  );
}
