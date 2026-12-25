// The site of HELLFALL. All of it can be read without this; it holds the torch, turns the reel and lays out the weapons.
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const $ = (q, all) => all ? [...document.querySelectorAll(q)] : document.querySelector(q);

// The torch follows the hand. Somebody stands in the cell; once the light has been on her for a moment it fails, and she is gone.
const cell = $(".cell"), torch = $(".torch"), wall = $("#wall");
{
  let to = [.3, .42], at = [.3, .42], held = false, seen = 0, shown = true, was = performance.now(), begun = was;
  const HER = [+getComputedStyle(cell).getPropertyValue("--her-x") || .5, .5];
  const alone = () => { cell.classList.add("alone"); wall.textContent = wall.dataset.told; };
  const fail = async () => {
    for (const [out, ms] of [[1, 90], [0, 70], [1, 60], [0, 130], [1, 620]]) {
      cell.classList.toggle("out", !!out);
      if (out && ms > 500) alone();
      await new Promise(r => setTimeout(r, ms));
    }
    cell.classList.remove("out");
  };
  const step = now => {
    if (!shown) return;
    const dt = Math.min(.05, (now - was) / 1000), t = (now - begun) / 1000; was = now;
    if (!held) to = [.5 + Math.cos(t * .55 + 2.6) * .3, .45 + Math.sin(t * .9) * .07]; // nobody holds it: it looks about by itself
    at = at.map((v, i) => v + (to[i] - v) * (1 - Math.exp(-dt * 7)));
    torch.style.setProperty("--at", `${at[0] * 100}% ${at[1] * 100}%`);
    if (seen >= 0) {
      const near = Math.abs(at[0] - HER[0]) * innerWidth < Math.max(110, innerWidth * .07) && Math.abs(at[1] - HER[1]) < .2;
      seen = near ? seen + dt : Math.max(0, seen - dt * .5);
      if (seen > .75 && t > 1.5) { seen = -1; fail(); }
    }
    requestAnimationFrame(step);
  };
  const hold = e => { const r = cell.getBoundingClientRect(); held = true; to = [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; };
  if (still) { torch.style.webkitMaskImage = torch.style.maskImage = "none"; }
  else {
    cell.addEventListener("pointermove", hold, { passive: true });
    cell.addEventListener("pointerdown", hold, { passive: true });
    cell.addEventListener("pointerleave", () => { held = false; });
    new IntersectionObserver(([e]) => { const before = shown; shown = e.isIntersecting; if (shown && !before) { was = performance.now(); requestAnimationFrame(step); } }).observe(cell);
    requestAnimationFrame(step);
  }
}

// the trailer: "watch" also starts it, the reel under it jumps
const trailer = $(".film video"), reel = $(".reel button", true);
$('a[href="#trailer"].plate').addEventListener("click", () => trailer.play().catch(() => {}));
const jump = b => {
  const go = () => { trailer.currentTime = +b.dataset.at; trailer.play().catch(() => {}); };
  if (trailer.readyState > 0) go(); else { trailer.addEventListener("loadedmetadata", go, { once: true }); trailer.preload = "metadata"; trailer.load(); }
};
reel.forEach(b => b.addEventListener("click", () => jump(b)));
trailer.addEventListener("timeupdate", () => {
  const now = reel.findLast(b => trailer.currentTime >= +b.dataset.at - .05);
  reel.forEach(b => b.setAttribute("aria-current", b === now));
});

// the workbench
const shot = $("#shot"), guns = $(".rack button", true), parts = $("#parts > div", true);
let near = false;
const take = b => {
  guns.forEach(g => g.setAttribute("aria-pressed", g === b));
  parts.forEach(p => { p.hidden = p.dataset.of !== b.dataset.gun; });
  shot.poster = `media/${b.dataset.gun}.jpg`;
  shot.src = `media/${b.dataset.gun}.mp4`;
  if (near && !still) shot.play().catch(() => {});
};
guns.forEach(b => b.addEventListener("click", () => take(b)));
take(guns[1]);
new IntersectionObserver(([e]) => { near = e.isIntersecting; if (still) shot.controls = true; else near ? shot.play().catch(() => {}) : shot.pause(); }, { threshold: .25 }).observe(shot);
