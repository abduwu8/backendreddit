import type {
  ExtensionMessageMap,
  ExtensionResponse,
  ThreadSummary,
} from "../types/reddit";

export async function sendExtensionMessage<T extends keyof ExtensionMessageMap>(
  type: T,
  payload: ExtensionMessageMap[T],
): Promise<ExtensionResponse> {
  return chrome.runtime.sendMessage({ type, payload });
}

export async function summarizeThreadViaBackground(
  thread: ExtensionMessageMap["SUMMARIZE_THREAD"]["thread"],
): Promise<ThreadSummary> {
  const response = await sendExtensionMessage("SUMMARIZE_THREAD", { thread });
  if (!response.success || !response.data) {
    throw new Error(response.error ?? "Failed to analyze thread");
  }
  return response.data as ThreadSummary;
}
