/* Small helpers used on every page. The menu, sidebar and footer are already
   written into each page by build.py, so the site still works without this file. */
{
  /* Mobile menu */
  const burger = document.querySelector(".burger");
  const menu = document.getElementById("menu");
  if (burger && menu) burger.addEventListener("click", () => burger.setAttribute("aria-expanded", menu.classList.toggle("open")));

  /* Tools button */
  const tools = document.querySelector(".tools");
  if (tools) {
    const btn = tools.querySelector(":scope > button");
    btn.hidden = false;
    btn.addEventListener("click", () => btn.setAttribute("aria-expanded", tools.classList.toggle("open")));
    document.addEventListener("click", e => { if (!tools.contains(e.target)) tools.classList.remove("open"); });
    document.addEventListener("keydown", e => { if (e.key === "Escape") tools.classList.remove("open"); });
    const print = tools.querySelector("[data-print]");
    if (print) print.addEventListener("click", () => { try { window.print(); } catch (_) {} });
  }

  /* Remember the language the visitor chooses */
  for (const a of document.querySelectorAll("a[data-lang]")) {
    a.addEventListener("click", () => { try { localStorage.setItem("lang", a.dataset.lang); } catch (_) {} });
  }

  /* Email addresses are stored encoded (against spam robots) and shown here */
  for (const a of document.querySelectorAll("a[data-eml]")) {
    try {
      const addr = atob(a.dataset.eml);
      a.href = "mailto:" + addr;
      a.innerHTML = a.innerHTML.replace(/\S+ \[at\] \S+/, addr);
    } catch (_) {}
  }

  /* Contact form */
  const form = document.getElementById("msg");
  if (form) {
    const status = document.getElementById("f-status");
    const fr = document.documentElement.lang === "fr";
    form.addEventListener("submit", async e => {
      e.preventDefault();
      const v = id => document.getElementById(id).value.trim();
      const service = !!form.getAttribute("action");
      if (!v("f-name") || !v("f-body") || (service && !v("f-email-from"))) {
        status.textContent = fr ? "Merci de remplir tous les champs." : "Please fill in all the fields.";
        return;
      }
      if (service) {
        /* Formspree: send the message without leaving the page */
        try {
          const r = await fetch(form.action, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } });
          if (!r.ok) throw new Error();
          form.reset();
          status.textContent = fr ? "Merci, votre message a bien été envoyé." : "Thank you, your message has been sent.";
        } catch (_) {
          status.textContent = fr ? "L'envoi a échoué. Merci d'écrire directement par e-mail." : "Sending failed. Please write by email instead.";
        }
      } else {
        /* No form service: open the visitor's email app */
        const to = atob(form.dataset.to);
        location.href = "mailto:" + to + "?subject=" + encodeURIComponent(v("f-subject")) +
          "&body=" + encodeURIComponent(v("f-body") + "\n\n— " + v("f-name"));
        status.textContent = fr ? "Votre application de messagerie devrait s'ouvrir." : "Your email app should open now.";
      }
    });
  }
}
