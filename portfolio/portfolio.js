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

const filters = document.querySelector(".filters");
const projects = [...document.querySelectorAll("[data-platform]")];
function selectPlatform(platform) {
  for (const button of filters.querySelectorAll("button")) {
    button.setAttribute("aria-pressed", String(button.dataset.filter === platform));
  }
  for (const project of projects) {
    project.hidden = platform !== "all" && project.dataset.platform !== platform;
  }
  const count = projects.filter(project => !project.hidden).length;
  document.querySelector("#filter-status").textContent = count + " projects shown";
}
filters.hidden = false;
filters.addEventListener("click", event => {
  const chosen = event.target.closest("button[data-filter]");
  if (chosen) selectPlatform(chosen.dataset.filter);
});

function revealTarget() {
  const target = document.getElementById(location.hash.slice(1));
  if (!target) return;
  if (target.closest("[data-platform]")?.hidden) selectPlatform("all");
  if (target.id === "e-sathi" || target.id === "walkthrough") {
    document.querySelector("#walkthrough").open = true;
  } else if (target.id === "activity") {
    document.querySelector("#activity").open = true;
  }
}
window.addEventListener("hashchange", revealTarget);
revealTarget();
