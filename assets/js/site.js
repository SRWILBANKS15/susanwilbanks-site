/* ==========================================================================
   susanwilbanks.com — Interactive UI (Tabs, Glossary Search, Filters, Forms)
   ========================================================================== */

(function () {
  "use strict";

  // 1. Mobile Navigation Toggle
  const navToggle = document.querySelector("[data-nav-toggle]");
  const siteNav = document.querySelector("[data-site-nav]");
  if (navToggle && siteNav) {
    navToggle.addEventListener("click", () => {
      const expanded = siteNav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(expanded));
    });
  }

  // 2. Book Companion Tabs (with URL hash support)
  const tabButtons = document.querySelectorAll("[data-tab-target]");
  const tabPanels = document.querySelectorAll("[data-tab-panel]");
  function activateTab(tabId) {
    if (!tabId) return;
    let found = false;
    tabButtons.forEach((btn) => {
      const active = btn.getAttribute("data-tab-target") === tabId;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", String(active));
      if (active) found = true;
    });
    if (!found) return;
    tabPanels.forEach((panel) => {
      panel.classList.toggle("active", panel.getAttribute("data-tab-panel") === tabId);
    });
  }

  if (tabButtons.length > 0) {
    tabButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-tab-target");
        activateTab(target);
        history.replaceState(null, "", "#" + target);
      });
    });

    const initialHash = window.location.hash.replace("#", "");
    if (initialHash) {
      if (initialHash === "glossary" || initialHash === "quick-ref") {
        activateTab("student");
        const el = document.getElementById(initialHash);
        if (el) setTimeout(() => el.scrollIntoView({ behavior: "smooth" }), 50);
      } else {
        activateTab(initialHash);
      }
    }
  }

  // 3. Interactive Glossary Search, Chapter Filter, and A-Z Bar
  const glossaryRoot = document.querySelector("[data-glossary-root]");
  if (glossaryRoot) {
    const searchInput = glossaryRoot.querySelector("[data-glossary-search]");
    const chapterSelect = glossaryRoot.querySelector("[data-glossary-chapter]");
    const countEl = glossaryRoot.querySelector("[data-glossary-count]");
    const letterBtns = glossaryRoot.querySelectorAll("[data-glossary-letter]");
    const items = Array.from(glossaryRoot.querySelectorAll("[data-glossary-item]"));
    let activeLetter = "ALL";

    function filterGlossary() {
      const query = (searchInput ? searchInput.value : "").trim().toLowerCase();
      const ch = chapterSelect ? chapterSelect.value : "ALL";
      let visible = 0;

      items.forEach((item) => {
        const term = item.getAttribute("data-term") || "";
        const def = item.getAttribute("data-def") || "";
        const itemCh = item.getAttribute("data-ch") || "";
        const firstLetter = (term[0] || "").toUpperCase();

        const matchesQuery = !query || term.includes(query) || def.includes(query);
        const matchesCh = ch === "ALL" || itemCh === ch;
        const matchesLetter =
          activeLetter === "ALL" ||
          (activeLetter === "#" ? !/[A-Z]/.test(firstLetter) : firstLetter === activeLetter);

        const show = matchesQuery && matchesCh && matchesLetter;
        item.style.display = show ? "" : "none";
        if (show) visible++;
      });

      if (countEl) {
        countEl.textContent = `Showing ${visible} of ${items.length} terms`;
      }
    }

    if (searchInput) searchInput.addEventListener("input", filterGlossary);
    if (chapterSelect) chapterSelect.addEventListener("change", filterGlossary);
    letterBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeLetter = btn.getAttribute("data-glossary-letter") || "ALL";
        letterBtns.forEach((b) => b.classList.toggle("active", b === btn));
        filterGlossary();
      });
    });
    filterGlossary();
  }

  // 4. Web Apps Audience Filter
  const appFilterBtns = document.querySelectorAll("[data-app-filter]");
  const appCards = document.querySelectorAll("[data-app-category]");
  if (appFilterBtns.length > 0) {
    appFilterBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const filter = btn.getAttribute("data-app-filter");
        appFilterBtns.forEach((b) => b.classList.toggle("active", b === btn));
        appCards.forEach((card) => {
          const cat = card.getAttribute("data-app-category");
          card.style.display = filter === "all" || cat === filter ? "" : "none";
        });
      });
    });
  }

  // 5. Smart Static Forms (Formspree/Web3Forms if configured, graceful mailto fallback otherwise)
  const smartForms = document.querySelectorAll("[data-smart-form]");
  smartForms.forEach((form) => {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const endpoint = (form.getAttribute("data-endpoint") || "").trim();
      const fallbackEmail = form.getAttribute("data-fallback-email") || "swilbank@samford.edu";
      const subject = form.getAttribute("data-subject") || "susanwilbanks.com Inquiry";
      const statusEl = form.querySelector("[data-form-status]");
      const formData = new FormData(form);

      if (endpoint) {
        if (statusEl) {
          statusEl.style.color = "#46575F";
          statusEl.textContent = "Sending...";
        }
        try {
          const payload = { _subject: subject, _template: "table", _captcha: "false" };
          for (const [k, v] of formData.entries()) {
            payload[k] = v;
          }
          const resp = await fetch(endpoint, {
            method: "POST",
            body: JSON.stringify(payload),
            headers: {
              "Content-Type": "application/json",
              Accept: "application/json",
            },
          });
          if (resp.ok) {
            form.reset();
            if (statusEl) {
              statusEl.style.color = "#1B5E42";
              statusEl.textContent = "Thank you — your message has been sent!";
            }
            return;
          }
        } catch (_err) {
          // Fall through to mailto backup
        }
      }

      // Graceful mailto fallback so forms work immediately out of the box
      const lines = [];
      for (const [k, v] of formData.entries()) {
        if (v && !k.startsWith("_")) {
          lines.push(`${k}: ${v}`);
        }
      }
      const mailtoUrl =
        `mailto:${encodeURIComponent(fallbackEmail)}` +
        `?subject=${encodeURIComponent(subject)}` +
        `&body=${encodeURIComponent(lines.join("\n"))}`;

      if (statusEl) {
        statusEl.style.color = "#0D3B46";
        statusEl.innerHTML =
          `Opening your email app to send this message to <strong>${fallbackEmail}</strong>. ` +
          `(<a href="${mailtoUrl}">Click here if it did not open automatically.</a>)`;
      }
      window.location.href = mailtoUrl;
    });
  });
})();
