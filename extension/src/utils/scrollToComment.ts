const COMMENT_SELECTORS = (commentId: string) => [
  `shreddit-comment[thingid="${commentId}"]`,
  `shreddit-comment[id="${commentId}"]`,
  `[data-fullname="${commentId}"]`,
  `#${CSS.escape(commentId)}`,
];

export function scrollToComment(commentId: string): boolean {
  for (const selector of COMMENT_SELECTORS(commentId)) {
    const element = document.querySelector(selector);
    if (!element) continue;

    element.scrollIntoView({ behavior: "smooth", block: "center" });
    element.classList.add("rti-highlight-comment");
    window.setTimeout(() => element.classList.remove("rti-highlight-comment"), 2500);
    return true;
  }

  return false;
}
