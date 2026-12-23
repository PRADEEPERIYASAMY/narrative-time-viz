/*
 * After a click on a mark, bring the "From the text" panel into view: it
 * sits below the chart, often off screen. Watches the panel itself, so it
 * works whenever Dash redraws it, and only scrolls for a real source (not
 * the placeholder) that differs from the one already shown. Dash loads
 * this file automatically (src/assets/).
 */
(function () {
  let shown = "";
  function watch(panel) {
    new MutationObserver(function () {
      const real = panel.querySelector(".chips, .source-text, .source-empty + a");
      const text = panel.textContent;
      if (real && text !== shown) {
        shown = text;
        panel.scrollIntoView({ behavior: "smooth", block: "nearest" });
      } else if (!real) {
        shown = "";
      }
    }).observe(panel, { childList: true, subtree: true });
  }
  const wait = setInterval(function () {
    const panel = document.getElementById("source");
    if (panel) {
      clearInterval(wait);
      watch(panel);
    }
  }, 200);
})();
