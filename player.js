// Result cards and the record. Listens on the page, so new results just work.
const card = (el) => el.closest?.(".sb-card");
const part = (el, selector) => card(el).querySelector(selector);

// white card + needle: the needle sits further out the lower the match ranks
function select(chosen) {
  const cards = [...chosen.parentElement.children];
  cards.forEach((c) => c.classList.toggle("sb-card-selected", c === chosen));
  const record = document.querySelector("#results .sb-turntable");
  if (!record) return;
  const rank = cards.indexOf(chosen) + 1;
  const radius = 88 + (rank - 1) * 10;
  const x = 140 + radius;
  record.querySelector(".ring").setAttribute("r", radius);
  record.querySelector(".arm").setAttribute("d", `M322 40L${x + 30} 100L${x} 135`);
  record.querySelector(".needle").setAttribute("cx", x);
  record.querySelector("text").textContent = rank;
  record.setAttribute("aria-label", "Needle at match number " + rank);
}

function show(audio, playing) {
  const button = part(audio, ".sb-shape-btn");
  button.classList.toggle("playing", playing);
  button.setAttribute("aria-label", button.getAttribute("aria-label").replace(/^(Play|Pause)/, playing ? "Pause" : "Play"));
}

document.addEventListener("click", (event) => {
  const proxy = event.target.closest("[data-click]");
  if (proxy) return document.querySelector(proxy.dataset.click)?.click();
  const chosen = event.target.closest("#results .results .sb-card");
  if (!chosen || event.target.closest("a, input")) return;
  select(chosen);
  if (!event.target.closest(".sb-shape-btn")) return;
  const audio = chosen.querySelector("audio");
  if (audio.paused) {
    audio.play().catch(() => chosen.querySelector(".sb-shape-btn").setAttribute("aria-label", "Can't play this track"));
  } else audio.pause();
});

document.addEventListener("input", (event) => {
  if (!event.target.matches(".seek")) return;
  const audio = part(event.target, "audio");
  event.target.style.setProperty("--done", event.target.value + "%");
  if (audio.duration) audio.currentTime = (event.target.value / 100) * audio.duration;
});

// media events do not bubble, so catch them on the way down
document.addEventListener("play", (event) => {
  if (!card(event.target)) return;
  document.querySelectorAll("#results audio").forEach((other) => { if (other !== event.target) other.pause(); });
  show(event.target, true);
}, true);
document.addEventListener("pause", (event) => {
  if (card(event.target)) show(event.target, false);
}, true);
document.addEventListener("timeupdate", (event) => {
  const audio = event.target;
  if (!card(audio) || !audio.duration) return;
  const percent = (audio.currentTime / audio.duration) * 100;
  const seek = part(audio, ".seek");
  seek.value = percent;
  seek.style.setProperty("--done", percent + "%");
}, true);
