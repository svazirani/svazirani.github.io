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

// Tripwire demo: switch between results without and with defenses.
const value = document.getElementById("leak-value");
const fill = document.getElementById("leak-fill");
document.querySelectorAll(".seg-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".seg-btn").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
    const v = btn.dataset.leak;
    value.textContent = v + "%";
    fill.style.setProperty("--v", v);
  });
});
