import { THREAD_URL_PATTERNS } from "./constants";

/** Normalize pathname to the thread root (strip comment permalinks). */
export function getThreadPathKey(url = location.href): string {
  try {
    const pathname = new URL(url).pathname.replace(/\/$/, "");
    const match = pathname.match(/^(.*\/comments\/[^/]+)/);
    return match?.[1] ?? pathname;
  } catch {
    return "";
  }
}

export function getThreadIdFromUrl(url = location.href): string | null {
  const pathKey = getThreadPathKey(url);
  const match = pathKey.match(/\/comments\/([^/]+)/);
  return match?.[1] ?? null;
}

export function isThreadPage(url = location.href): boolean {
  return THREAD_URL_PATTERNS.some((pattern) => pattern.test(url));
}

/** Stable key for the currently visible Reddit thread. */
export function getActiveThreadKey(): string {
  const pathKey = getThreadPathKey();
  const postEl = document.querySelector("shreddit-post");
  const domPostId =
    postEl?.getAttribute("id") ??
    postEl?.getAttribute("post-id") ??
    document.querySelector(".thing.link")?.getAttribute("data-fullname") ??
    "";
  return `${pathKey}|${domPostId}`;
}

export function setupLiveThreadWatcher(
  onThreadChange: (threadKey: string) => void,
): () => void {
  let lastKey = getActiveThreadKey();
  let debounceTimer: ReturnType<typeof setTimeout> | null = null;

  const notifyIfChanged = () => {
    const currentKey = getActiveThreadKey();
    if (currentKey === lastKey) return;
    lastKey = currentKey;
    onThreadChange(currentKey);
  };

  const scheduleCheck = () => {
    if (debounceTimer) clearTimeout(debounceTimer);
    debounceTimer = setTimeout(notifyIfChanged, 150);
  };

  const originalPushState = history.pushState.bind(history);
  const originalReplaceState = history.replaceState.bind(history);

  history.pushState = (...args) => {
    originalPushState(...args);
    scheduleCheck();
  };

  history.replaceState = (...args) => {
    originalReplaceState(...args);
    scheduleCheck();
  };

  window.addEventListener("popstate", scheduleCheck);

  const pollTimer = setInterval(notifyIfChanged, 500);

  const observer = new MutationObserver(scheduleCheck);
  observer.observe(document.documentElement, {
    subtree: true,
    childList: true,
    attributes: true,
    attributeFilter: ["id", "post-id", "post-title", "data-fullname"],
  });

  return () => {
    if (debounceTimer) clearTimeout(debounceTimer);
    clearInterval(pollTimer);
    observer.disconnect();
    history.pushState = originalPushState;
    history.replaceState = originalReplaceState;
    window.removeEventListener("popstate", scheduleCheck);
  };
}
