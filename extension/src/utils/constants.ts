export const EXTENSION_NAME = "Reddit Thread Intelligence";
export const EXTENSION_ID = "rti-panel";

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export const THREAD_URL_PATTERNS = [
  /^https:\/\/www\.reddit\.com\/r\/[^/]+\/comments\/[^/]+/,
  /^https:\/\/old\.reddit\.com\/r\/[^/]+\/comments\/[^/]+/,
  /^https:\/\/www\.reddit\.com\/comments\/[^/]+/,
] as const;

export const PANEL_WIDTH = 380;
export const PANEL_MAX_HEIGHT = "85vh";
export const TOGGLE_BUTTON_ID = "rti-toggle-button";
export const PANEL_HOST_ID = "rti-panel-host";
