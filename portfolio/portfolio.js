const filters = document.querySelector(".work-filters");
const cards = document.querySelectorAll("#open-source [data-kind]");
const options = filters.querySelectorAll("button");
for (const option of options) {
  option.addEventListener("click", () => {
    for (const other of options) other.setAttribute("aria-pressed", String(other === option));
    for (const card of cards) {
      card.hidden = option.dataset.show !== "all" && card.dataset.kind !== option.dataset.show;
    }
  });
}
filters.hidden = false;

const comparison = document.querySelector("#comparison");
const result = document.querySelector("#next-problems");

function updateComparison() {
  const mine = new Set(Array.from(comparison.querySelectorAll('input[name="you"]:checked'), input => input.value));
  const rival = Array.from(comparison.querySelectorAll('input[name="rival"]:checked'), input => input.value);
  const next = rival.filter(problem => !mine.has(problem));
  result.textContent = next.length ? next.join(", ") : "No problems to catch up";
}
comparison.addEventListener("change", updateComparison);
for (const group of comparison.querySelectorAll("fieldset")) group.disabled = false;
updateComparison();

function revealTarget() {
  const target = document.getElementById(location.hash.slice(1));
  if (!target) return;
  if (target.id === "e-sathi" || target.id === "walkthrough") {
    if (document.querySelector("#e-sathi").hidden) {
      filters.querySelector('[data-show="all"]').click();
      target.scrollIntoView();
    }
    document.querySelector("#walkthrough").open = true;
  } else if (target.id === "activity") {
    document.querySelector("#activity").open = true;
  }
}
window.addEventListener("hashchange", revealTarget);
revealTarget();

const links = [...document.querySelectorAll("nav a")];
const sections = links.map(link => document.querySelector(link.hash));
function highlightSection() {
  const cutoff = window.innerHeight * 0.32;
  const atBottom = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2;
  const current = atBottom
    ? links.length - 1
    : sections.findLastIndex(section => section.getBoundingClientRect().top <= cutoff);
  links.forEach((link, index) => {
    if (index === Math.max(0, current)) {
      link.setAttribute("aria-current", "location");
    } else {
      link.removeAttribute("aria-current");
    }
  });
}
window.addEventListener("scroll", highlightSection, { passive: true });
window.addEventListener("resize", highlightSection);
highlightSection();
