// The site of HELLFALL. Everything can be read without it; it moves the picture of the menu, the cage, and shows the clips.
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const $ = (q, all) => all ? [...document.querySelectorAll(q)] : document.querySelector(q);

// the layers of the first picture, as in the menu of the game: the nearer, the farther they move
const hero = $(".hero"), layers = $(".stage img", true);
if (!still) {
  let to = [0, 0], at = [0, 0], shown = true;
  const canvas = $("#embers"), pen = canvas.getContext("2d");
  const embers = Array.from({ length: 60 }, () => ({ x: Math.random(), y: Math.random(), v: .04 + Math.random() * .11, s: 2 + Math.random() * 3 | 0, p: Math.random() * 6 }));
  addEventListener("pointermove", e => { to = [e.clientX / innerWidth * 2 - 1, e.clientY / innerHeight * 2 - 1]; }, { passive: true });
  const fit = () => { canvas.width = hero.clientWidth; canvas.height = hero.clientHeight; };
  addEventListener("resize", fit); fit();
  let was = performance.now();
  const step = now => {
    if (!shown) return;
    const dt = Math.min(.05, (now - was) / 1000); was = now;
    at = at.map((v, i) => v + (to[i] - v) * (1 - Math.exp(-dt * 5)));
    for (const l of layers) {
      const k = l.dataset.deep * innerWidth / 1920;
      l.style.setProperty("--x", -at[0] * k + "px");
      l.style.setProperty("--y", -at[1] * k * .5 + "px");
    }
    pen.clearRect(0, 0, canvas.width, canvas.height);
    for (const e of embers) {
      e.y = (e.y - e.v * dt + 1) % 1;
      pen.fillStyle = `rgba(255,${140 + e.s * 14},60,${.35 + .5 * Math.abs(Math.sin(now / 400 + e.p))})`;
      pen.fillRect(e.x * canvas.width + Math.sin(now / 900 + e.p) * 16, e.y * canvas.height, e.s, e.s);
    }
    requestAnimationFrame(step);
  };
  new IntersectionObserver(([e]) => { const before = shown; shown = e.isIntersecting; if (shown && !before) { was = performance.now(); requestAnimationFrame(step); } }).observe(hero);
  requestAnimationFrame(step);
}

// the trailer: "watch" also starts it
const trailer = $(".film video");
$('a[href="#trailer"]').addEventListener("click", () => trailer.play().catch(() => {}));

// what one can do in a fight
const clip = $("#move"), told = $("#told"), moves = $(".moves button", true);
let near = false;
const choose = b => {
  moves.forEach(m => m.setAttribute("aria-pressed", m === b));
  told.textContent = b.dataset.told;
  clip.poster = `media/${b.dataset.clip}.jpg`;
  clip.src = `media/${b.dataset.clip}.mp4`;
  if (near && !still) clip.play().catch(() => {});
};
moves.forEach(b => b.addEventListener("click", () => { choose(b); if (still) clip.controls = true; }));
choose(moves[0]);
new IntersectionObserver(([e]) => { near = e.isIntersecting; if (still) clip.controls = true; else near ? clip.play().catch(() => {}) : clip.pause(); }, { threshold: .25 }).observe(clip);

// who waits below
const who = $("#who"), foes = $(".line button", true);
const show = b => {
  foes.forEach(f => f.setAttribute("aria-pressed", f === b));
  const name = document.createElement("b");
  name.textContent = b.dataset.name;
  who.replaceChildren(name, b.dataset.told);
};
foes.forEach(b => { b.addEventListener("click", () => show(b)); b.addEventListener("pointerenter", e => e.pointerType === "mouse" && show(b)); });
show(foes[1]);

// how deep the cage is
const deep = $("#deep"), stops = $(".level", true);
const sink = () => {
  const mid = innerHeight / 2;
  let m = 0;
  for (const s of stops) {
    const r = s.getBoundingClientRect(), k = Math.min(1, Math.max(0, (mid - r.top) / r.height));
    if (k > 0) m = +s.dataset.from + (s.dataset.to - s.dataset.from) * k;
  }
  deep.textContent = `${m > 0 ? "−" : ""}${Math.round(Math.abs(m))} ${deep.dataset.unit}`;
};
addEventListener("scroll", sink, { passive: true });
sink();
