/* Light / dark mode. Runs before the page is drawn, so there is no flash of the wrong colours.
   The visitor's choice (auto, dark or light) is kept only in their own browser. */
(function () {
  var root = document.documentElement, KEY = "theme";
  function get() { try { return localStorage.getItem(KEY) || "auto"; } catch (e) { return "auto"; } }
  function apply(mode) {
    if (mode === "auto") root.removeAttribute("data-theme"); else root.setAttribute("data-theme", mode);
  }
  apply(get());
  document.addEventListener("DOMContentLoaded", function () {
    var btn = document.querySelector(".theme");
    if (!btn) return;
    var names = { auto: "Theme: automatic", dark: "Theme: dark", light: "Theme: light" };
    function show(mode) { btn.dataset.mode = mode; btn.title = names[mode]; btn.setAttribute("aria-label", names[mode] + " (click to change)"); }
    show(get()); btn.classList.add("ready");
    btn.addEventListener("click", function () {
      var next = { auto: "dark", dark: "light", light: "auto" }[get()];
      try { localStorage.setItem(KEY, next); } catch (e) {}
      apply(next); show(next);
    });
  });
})();
