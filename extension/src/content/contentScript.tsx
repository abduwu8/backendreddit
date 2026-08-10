import { createRoot, type Root } from "react-dom/client";
import { TOGGLE_BUTTON_ID, PANEL_HOST_ID } from "../utils/constants";
import { setupLiveThreadWatcher } from "../utils/threadNavigation";
import styles from "../index.css?inline";
import App from "../App";

const REDDIT_ICON_SVG = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="16" height="16" fill="#FF4500" aria-hidden="true"><path d="M12 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0zm5.01 4.744c.688 0 1.25.561 1.25 1.249a1.25 1.25 0 0 1-2.498.056l-2.597-.547-.8 3.747c1.824.07 3.48.632 4.674 1.488.308-.309.73-.491 1.207-.491.968 0 1.754.786 1.754 1.754 0 .716-.435 1.333-1.01 1.614a3.111 3.111 0 0 1 .042.52c0 2.694-3.03 4.875-6.771 4.875-3.741 0-6.771-2.181-6.771-4.875 0-.183.015-.366.043-.534A1.748 1.748 0 0 1 4.028 12c0-.968.786-1.754 1.754-1.754.463 0 .898.196 1.207.49 1.207-.883 2.878-1.43 4.744-1.487l.885-4.182a.342.342 0 0 1 .14-.197.35.35 0 0 1 .238-.042l2.906.617a1.214 1.214 0 0 1 1.108-.701zM9.25 12C8.561 12 8 12.562 8 13.25c0 .687.561 1.248 1.25 1.248.687 0 1.248-.561 1.248-1.249 0-.688-.561-1.249-1.249-1.249zm5.5 0c-.687 0-1.248.561-1.248 1.25 0 .687.561 1.248 1.249 1.248.688 0 1.249-.561 1.249-1.249 0-.687-.562-1.249-1.25-1.249zm-5.466 3.99a.327.327 0 0 0-.231.094.33.33 0 0 0 0 .463c.842.842 2.484.913 2.961.913.477 0 2.105-.056 2.961-.913a.361.361 0 0 0 .029-.463.33.33 0 0 0-.464 0c-.547.533-1.684.73-2.512.73-.828 0-1.979-.196-2.512-.73a.326.326 0 0 0-.232-.095z"/></svg>`;

let reactRoot: Root | null = null;
let panelHost: HTMLElement | null = null;
let toggleButton: HTMLButtonElement | null = null;

function createToggleButton(): HTMLButtonElement {
  const button = document.createElement("button");
  button.id = TOGGLE_BUTTON_ID;
  button.type = "button";
  button.setAttribute("aria-label", "Open Reddit Thread Intelligence");

  const iconWrap = document.createElement("span");
  iconWrap.innerHTML = REDDIT_ICON_SVG;
  iconWrap.style.display = "flex";
  iconWrap.style.alignItems = "center";

  const label = document.createElement("span");
  label.textContent = "Thread Intelligence";

  button.append(iconWrap, label);

  Object.assign(button.style, {
    position: "fixed",
    bottom: "24px",
    right: "24px",
    zIndex: "2147483646",
    display: "inline-flex",
    alignItems: "center",
    gap: "8px",
    padding: "10px 16px",
    borderRadius: "5px",
    border: "2px solid #000000",
    background: "#ff914d",
    color: "#000000",
    fontSize: "13px",
    fontWeight: "600",
    fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
    cursor: "pointer",
    boxShadow: "4px 4px 0px 0px #000000",
    transition: "transform 0.1s ease, box-shadow 0.1s ease",
  });

  button.addEventListener("mouseenter", () => {
    button.style.transform = "translate(2px, 2px)";
    button.style.boxShadow = "2px 2px 0px 0px #000000";
  });

  button.addEventListener("mouseleave", () => {
    button.style.transform = "translate(0, 0)";
    button.style.boxShadow = "4px 4px 0px 0px #000000";
  });

  button.addEventListener("click", togglePanel);
  return button;
}

function createPanelHost(): HTMLElement {
  const host = document.createElement("div");
  host.id = PANEL_HOST_ID;

  Object.assign(host.style, {
    position: "fixed",
    bottom: "80px",
    right: "24px",
    zIndex: "2147483647",
    display: "none",
  });

  const shadow = host.attachShadow({ mode: "open" });

  const styleEl = document.createElement("style");
  styleEl.textContent = styles;
  shadow.appendChild(styleEl);

  const rootEl = document.createElement("div");
  rootEl.id = "rti-root";
  shadow.appendChild(rootEl);

  reactRoot = createRoot(rootEl);
  reactRoot.render(<App />);

  return host;
}

function openPanel(): void {
  if (!panelHost) {
    panelHost = createPanelHost();
    document.body.appendChild(panelHost);
  }
  panelHost.style.display = "block";
  if (toggleButton) toggleButton.style.display = "none";
  window.dispatchEvent(new CustomEvent("rti:thread-changed"));
}

function closePanel(): void {
  if (panelHost) panelHost.style.display = "none";
  if (toggleButton) toggleButton.style.display = "inline-flex";
}

function togglePanel(): void {
  if (panelHost?.style.display === "block") {
    closePanel();
  } else {
    openPanel();
  }
}

function init(): void {
  if (document.getElementById(TOGGLE_BUTTON_ID)) return;

  toggleButton = createToggleButton();
  document.body.appendChild(toggleButton);

  window.addEventListener("rti:close-panel", closePanel);

  setupLiveThreadWatcher(() => {
    window.dispatchEvent(new CustomEvent("rti:thread-changed"));
  });

  console.info("[RTI] Content script initialized");
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", init);
} else {
  init();
}

export {};
