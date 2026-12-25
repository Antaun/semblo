// Result cards and the record. Listens on the page, so new results just work.
const card = (el) => el.closest?.(".sb-card");
const part = (el, selector) => card(el).querySelector(selector);

const deck = () => document.querySelector("#results .sb-deck");
const chosenAudio = () => deck()?.querySelector(".sb-card-selected audio");
const percent = (audio) => (audio.duration ? (audio.currentTime / audio.duration) * 100 : 0);

function position(value) {
  const seek = deck().querySelector(".seek");
  seek.value = value;
}

// radius, pivot and needle height of the phone and desktop records
const RECORDS = { small: [88, 10, 140, 322, 40, 30, 100, 135], large: [145, 32, 300, 650, 60, 75, 175, 300] };

// white card, title and needles: the needle sits further out the lower the match ranks
function select(chosen) {
  const cards = [...chosen.parentElement.children];
  cards.forEach((c) => c.classList.toggle("sb-card-selected", c === chosen));
  const rank = cards.indexOf(chosen) + 1;
  deck().querySelectorAll(".sb-turntable").forEach((record) => {
    const [ring, step, centre, px, py, elbowX, elbowY, y] = RECORDS[record.matches(".sb-turntable-large") ? "large" : "small"];
    const radius = ring + (rank - 1) * step;
    const x = centre + radius;
    record.querySelector(".ring").setAttribute("r", radius);
    record.querySelector(".arm").setAttribute("d", `M${px} ${py}L${x + elbowX} ${elbowY}L${x} ${y}`);
    record.querySelector(".needle").setAttribute("cx", x);
    record.querySelector("text").textContent = rank;
    record.setAttribute("aria-label", "Needle at match number " + rank);
  });
  deck().querySelector(".sb-deck-title").textContent = chosen.querySelector("h3").textContent;
  deck().querySelector(".deck-artist").textContent = chosen.dataset.artist;
  position(percent(chosen.querySelector("audio")));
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
  if (!chosen || event.target.closest("a")) return;
  select(chosen);
  if (!event.target.closest(".sb-shape-btn")) return;
  const audio = chosen.querySelector("audio");
  if (audio.paused) {
    audio.play().catch(() => chosen.querySelector(".sb-shape-btn").setAttribute("aria-label", "Can't play this track"));
  } else audio.pause();
});

document.addEventListener("input", (event) => {
  if (!event.target.matches("#results .seek")) return;
  const audio = chosenAudio();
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
  if (event.target === chosenAudio()) position(percent(event.target));
}, true);

// The design has one look; Gradio's dark mode (added from the device setting) makes text unreadable.
new MutationObserver(() => document.querySelectorAll(".dark").forEach((el) => el.classList.remove("dark")))
  .observe(document.documentElement, { attributes: true, attributeFilter: ["class"], subtree: true });
