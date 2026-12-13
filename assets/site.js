(() => {
  const nav = document.getElementById("navigation"),
    toggle = document.querySelector(".menu-toggle");
  if (nav && toggle) {
    toggle.addEventListener("click", () => {
      let open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      nav.classList.toggle("open", !open);
    });
    nav.addEventListener("click", (e) => {
      if (e.target.closest("a")) {
        toggle.setAttribute("aria-expanded", "false");
        nav.classList.remove("open");
      }
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        toggle.setAttribute("aria-expanded", "false");
        nav.classList.remove("open");
      }
    });
  }
  const gallery = document.querySelector("[data-gallery]");
  if (gallery) {
    document.querySelectorAll("[data-filter]").forEach((b) =>
      b.addEventListener("click", () => {
        document
          .querySelectorAll("[data-filter]")
          .forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
        gallery.querySelectorAll("[data-category]").forEach((x) => {
          x.hidden = b.dataset.filter !== "all" && x.dataset.category !== b.dataset.filter;
        });
      }),
    );
    const d = document.createElement("dialog");
    if (typeof d.showModal === "function") {
      d.className = "lightbox";
      d.innerHTML = '<button type="button" aria-label="Close image">×</button><img alt=""><p></p>';
      document.body.append(d);
      let last;
      d.querySelector("button").onclick = () => d.close();
      d.addEventListener("click", (e) => {
        if (e.target === d) d.close();
      });
      d.addEventListener("close", () => last?.focus());
      gallery.addEventListener("click", (e) => {
        let a = e.target.closest(".gallery-item");
        if (!a || e.ctrlKey || e.metaKey) return;
        e.preventDefault();
        last = a;
        d.querySelector("img").src = a.href;
        d.querySelector("img").alt = a.dataset.caption;
        d.querySelector("p").textContent = a.dataset.caption;
        d.showModal();
      });
    }
  }
})();
(() => {
  document.querySelectorAll("[data-stages]").forEach((view) => {
    view.querySelectorAll("[data-stage]").forEach((button) =>
      button.addEventListener("click", () => {
        const n = button.dataset.stage;
        view
          .querySelectorAll("[data-stage]")
          .forEach((x) => x.setAttribute("aria-pressed", String(x === button)));
        view
          .querySelectorAll("[data-stage-panel]")
          .forEach((x) => (x.hidden = x.dataset.stagePanel !== n));
      }),
    );
  });
})();
(() => {
  const config = window.OMNI_CONFIG || {};
  document.querySelectorAll("form.inquiry").forEach((form) => {
    const division = form.dataset.division,
      endpoint = config.formEndpoints?.[division],
      email = config.email || "cewlandscape@gmail.com",
      status = form.querySelector("[data-form-status]"),
      note = form.querySelector("[data-form-note]"),
      button = form.querySelector("button[type=submit]"),
      actions = form.querySelector(".form-actions");
    let draft = "";
    if (endpoint && /^https:\/\//.test(endpoint)) {
      button.textContent = "Send inquiry ↗";
      note.textContent = "Your inquiry will be sent directly to our team.";
    }
    form.querySelector("[data-copy]").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(draft);
        status.textContent = "Inquiry copied. Paste it into your email or message.";
      } catch (e) {
        status.textContent = "Copy was unavailable. Use the email link or call us.";
      }
    });
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (form.elements._gotcha.value) return;
      const f = new FormData(form);
      f.delete("_gotcha");
      if (
        (f.get("Preferred contact") === "Phone" && !f.get("Phone")) ||
        (f.get("Preferred contact") === "Email" && !f.get("Email"))
      ) {
        status.textContent =
          "Please enter the contact information for your preferred contact method.";
        return;
      }
      draft = Array.from(f, ([k, v]) => k + ": " + v).join("\n");
      const subject = "Omni Green " + division + " inquiry";
      form.querySelector("[data-email]").href =
        "mailto:" +
        email +
        "?subject=" +
        encodeURIComponent(subject) +
        "&body=" +
        encodeURIComponent(draft);
      actions.hidden = false;
      if (!endpoint || !/^https:\/\//.test(endpoint)) {
        status.textContent =
          "Your inquiry is ready. Open your email app or copy the message. Nothing has been sent yet.";
        return;
      }
      button.disabled = true;
      status.textContent = "Sending your inquiry…";
      try {
        f.set("Division", division);
        f.set("_subject", subject);
        const r = await fetch(endpoint, {
          method: "POST",
          body: f,
          headers: { Accept: "application/json" },
        });
        if (!r.ok) throw Error("Submission failed");
        status.textContent = "Thank you. Your inquiry was submitted.";
        form.reset();
        actions.hidden = true;
        window.gtag?.("event", "generate_lead", { division });
      } catch (e) {
        status.textContent =
          "The inquiry could not be submitted. Please use the email link or call us.";
      } finally {
        button.disabled = false;
      }
    });
  });
})();
(() => {
  const cfg = window.OMNI_CONFIG || {},
    form = document.querySelector("form.inquiry");
  if (form) {
    const q = new URLSearchParams(location.search);
    for (const [key, field] of [
      ["property", "Property type"],
      ["service", "Service"],
    ]) {
      const v = q.get(key),
        el = form.elements[field];
      if (v && el && Array.from(el.options).some((o) => o.value === v)) el.value = v;
    }
  }
  const script = document.currentScript;
  const base = script ? new URL("../", script.src) : null;
  const foot = document.querySelector(".footer>div:last-child");
  if (foot && base && !foot.querySelector("[data-privacy-link]")) {
    const link = document.createElement("a");
    link.href = new URL("privacy/", base);
    link.textContent = "Privacy notice";
    link.dataset.privacyLink = "";
    foot.insertBefore(link, foot.querySelector("small"));
  }
  const conf = window.OMNI_CONFIG || {};
  const target = document.querySelector(".footer>div:first-child");
  if (target) {
    for (const [key, label] of [
      ["googleBusinessUrl", "Google Business Profile"],
      ["facebookUrl", "Facebook"],
      ["instagramUrl", "Instagram"],
    ]) {
      const value = conf[key];
      if (typeof value === "string" && /^https:\/\//.test(value)) {
        let a = document.createElement("a");
        a.href = value;
        a.textContent = label;
        a.rel = "noopener";
        target.append(a);
      }
    }
  }
  const id = conf.analyticsMeasurementId;
  const valid = typeof id === "string" && /^G-[A-Z0-9]+$/.test(id);
  let consent = null;
  try {
    consent = localStorage.getItem("omni-analytics");
  } catch {}
  let loaded = false;
  const start = () => {
    if (!valid || loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () {
      window.dataLayer.push(arguments);
    };
    window.gtag("js", new Date());
    window.gtag("config", id, {
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
    });
    const tag = document.createElement("script");
    tag.async = true;
    tag.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.append(tag);
    document.addEventListener("click", (e) => {
      const a = e.target.closest("a");
      if (!a) return;
      if (a.getAttribute("href")?.startsWith("tel:")) window.gtag("event", "click_to_call");
      else if (a.classList.contains("scene-choice"))
        window.gtag("event", "select_division", {
          division: a.classList.contains("exterior") ? "Exteriors" : "Interiors",
        });
      else if (/\/contact\/?$/.test(new URL(a.href, location.href).pathname))
        window.gtag("event", "contact_click");
    });
  };
  if (consent === "yes") start();
  let panel;
  function prefs() {
    if (!valid) {
      const b = document.querySelector("[data-privacy-settings]");
      if (b) {
        let p = document.createElement("p");
        p.textContent = "Optional analytics is not enabled on this website.";
        b.replaceWith(p);
      }
      return;
    }
    if (panel) return;
    panel = document.createElement("aside");
    panel.className = "privacy-panel";
    panel.setAttribute("aria-label", "Optional analytics preferences");
    panel.innerHTML =
      '<strong>Optional website analytics</strong><p>Allow optional audience measurement to help improve the website? Declining does not affect access.</p><div><button type="button" class="button" data-consent="yes">Allow analytics</button><button type="button" class="button secondary" data-consent="no">Decline</button></div>';
    document.body.append(panel);
    panel.addEventListener("click", (e) => {
      const v = e.target.dataset.consent;
      if (!v) return;
      try {
        localStorage.setItem("omni-analytics", v);
      } catch {}
      panel.remove();
      panel = null;
      if (v === "yes") start();
      else if (loaded) location.reload();
    });
  }
  document
    .querySelectorAll("[data-privacy-settings]")
    .forEach((b) => b.addEventListener("click", prefs));
  if (valid && !consent) prefs();
})();
(() => {
  const clean = (p) => p.replace(/index\.html$/, "").replace(/\/$/, "");
  document.querySelectorAll(".nav a[href]").forEach((a) => {
    try {
      const u = new URL(a.href);
      if (
        u.origin === location.origin &&
        clean(u.pathname) === clean(location.pathname) &&
        !u.search
      )
        a.setAttribute("aria-current", "page");
    } catch {}
  });
})();
(() => {
  const c = window.OMNI_CONFIG || {};
  document.querySelectorAll("[data-instagram-feed]").forEach((el) => {
    const url = c.instagramFeedUrls?.[el.dataset.instagramFeed];
    if (typeof url !== "string" || !/^https:\/\//.test(url)) return;
    const button = document.createElement("button");
    button.className = "button";
    button.textContent = "Load Instagram feed";
    el.hidden = false;
    el.append(button);
    button.onclick = () => {
      const frame = document.createElement("iframe");
      frame.src = url;
      frame.title = "Instagram project feed";
      frame.loading = "lazy";
      frame.referrerPolicy = "strict-origin-when-cross-origin";
      frame.style.cssText = "width:100%;height:540px;border:0";
      el.replaceChildren(frame);
    };
  });
  if (/^https:\/\//.test(c.instagramUrl || ""))
    document.querySelectorAll("[data-instagram-profile]").forEach((a) => {
      a.href = c.instagramUrl;
      a.hidden = false;
    });
})();
(() => {
  const footer = document.querySelector(".footer");
  if (!footer || footer.querySelector(".vista-credit")) return;
  const credit = document.createElement("div");
  credit.className = "vista-credit";
  credit.style.cssText =
    "grid-column:1/-1;width:100%;text-align:center;font-size:11px;line-height:1.5;padding:14px 0 0;border-top:1px solid currentColor;opacity:.8";
  credit.append(document.createTextNode("Website design & maintenance by "));
  const link = document.createElement("a");
  link.href = "https://www.vistaventureco.com/";
  link.textContent = "Vista Venture Co.";
  link.style.cssText =
    "display:inline;text-decoration:underline;text-underline-offset:3px;font-size:inherit";
  credit.append(link);
  footer.append(credit);
})();
