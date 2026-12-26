// Nav turns solid once you scroll past the hero, and marks the section in view.
const nav = document.getElementById("nav");
const hero = document.getElementById("top");

new IntersectionObserver(
  ([entry]) => nav.classList.toggle("is-solid", !entry.isIntersecting),
  { rootMargin: "-64px 0px 0px 0px" }
).observe(hero);

const links = [...document.querySelectorAll('.nav ul a[href^="#"]')];
const sections = links.map((a) => document.querySelector(a.getAttribute("href")));
const sectionObserver = new IntersectionObserver(
  (entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      links.forEach((a) =>
        a.setAttribute("aria-current", a.getAttribute("href") === "#" + e.target.id ? "true" : "false")
      );
    });
  },
  { rootMargin: "-45% 0px -50% 0px" }
);
[hero, ...sections].forEach((s) => s && sectionObserver.observe(s));

// Tripwire chart: switch between the two models tested.
// Each row stores "rate,low,high" (95% interval) per model in data attributes.
const rows = document.querySelectorAll(".lad-row");
function showModel(model) {
  rows.forEach((row) => {
    const [v, lo, hi] = row.dataset[model].split(",").map(Number);
    row.style.setProperty("--v", v);
    row.style.setProperty("--lo", lo);
    row.style.setProperty("--hi", hi);
    row.classList.toggle("is-zero", v === 0);
    row.querySelector(".lad-val").textContent = v + "%";
  });
}
document.querySelectorAll(".seg-btn[data-model]").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".seg-btn[data-model]").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
    showModel(btn.dataset.model);
  });
});
showModel("ds");

// Assay screens: tabs with arrow-key support.
const tabs = [...document.querySelectorAll('.shots [role="tab"]')];
function selectTab(tab) {
  tabs.forEach((t) => {
    const on = t === tab;
    t.setAttribute("aria-selected", String(on));
    t.tabIndex = on ? 0 : -1;
    document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
  });
}
tabs.forEach((tab, i) => {
  tab.addEventListener("click", () => selectTab(tab));
  tab.addEventListener("keydown", (e) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!step) return;
    e.preventDefault();
    const next = tabs[(i + step + tabs.length) % tabs.length];
    selectTab(next);
    next.focus();
  });
});

// "View all projects" shows the smaller projects.
const moreBtn = document.getElementById("more-btn");
const moreGrid = document.getElementById("more-projects");
moreBtn.addEventListener("click", () => {
  const open = moreBtn.getAttribute("aria-expanded") !== "true";
  moreBtn.setAttribute("aria-expanded", String(open));
  moreGrid.hidden = !open;
  moreBtn.textContent = open ? "Show fewer projects" : "View all projects";
});
