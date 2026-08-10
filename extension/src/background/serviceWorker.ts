import { pingBackend, summarizeThread } from "../api/client";
import type {
  ExtensionMessageType,
  ExtensionRequest,
  ExtensionResponse,
} from "../types/reddit";

type MessageHandler = (
  payload: ExtensionRequest<ExtensionMessageType>["payload"],
) => Promise<unknown>;

const handlers: Record<ExtensionMessageType, MessageHandler> = {
  PING: async () => {
    const ok = await pingBackend();
    return { status: ok ? "ok" : "unavailable" };
  },

  SUMMARIZE_THREAD: async (payload) => {
    const { thread } = payload as ExtensionRequest<"SUMMARIZE_THREAD">["payload"];
    return summarizeThread(thread);
  },
};

chrome.runtime.onMessage.addListener(
  (
    message: ExtensionRequest<ExtensionMessageType>,
    _sender,
    sendResponse: (response: ExtensionResponse) => void,
  ) => {
    const handler = handlers[message.type];

    if (!handler) {
      sendResponse({ success: false, error: `Unknown message type: ${message.type}` });
      return false;
    }

    handler(message.payload)
      .then((data) => sendResponse({ success: true, data }))
      .catch((err: unknown) => {
        const error = err instanceof Error ? err.message : "Unknown error";
        sendResponse({ success: false, error });
      });

    return true;
  },
);

console.info("[RTI] Service worker initialized");
