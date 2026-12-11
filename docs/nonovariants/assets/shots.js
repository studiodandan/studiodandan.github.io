// The screenshots: a click opens one large in the dialog, and the arrows, the arrow keys or a swipe
// step through the rest. Esc, the close button or a click beside the picture closes it.
(() => {
  const box = document.querySelector(".lightbox");
  const shots = [...document.querySelectorAll(".screens .shot")];
  if (!box || !box.showModal || !shots.length) return;
  const img = box.querySelector(".lb-img");
  const count = box.querySelector(".lb-count");
  let at = 0;

  const show = (n) => {
    at = (n + shots.length) % shots.length;
    img.src = shots[at].href;
    img.alt = shots[at].querySelector("img").alt;
    count.textContent = `${at + 1} / ${shots.length}`;
    // The neighbours, so a step shows at once.
    for (const k of [at - 1, at + 1]) new Image().src = shots[(k + shots.length) % shots.length].href;
  };

  shots.forEach((a, i) => a.addEventListener("click", (e) => {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.button !== 0) return;
    e.preventDefault();
    show(i);
    document.documentElement.classList.add("lb-open");
    box.showModal();
  }));
  box.addEventListener("close", () => document.documentElement.classList.remove("lb-open"));
  box.querySelector(".lb-prev").addEventListener("click", () => show(at - 1));
  box.querySelector(".lb-next").addEventListener("click", () => show(at + 1));
  box.querySelector(".lb-close").addEventListener("click", () => box.close());
  // A click on the dark around the picture closes it.
  box.addEventListener("click", (e) => { if (e.target === box) box.close(); });
  box.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") { e.preventDefault(); show(at - 1); }
    if (e.key === "ArrowRight") { e.preventDefault(); show(at + 1); }
  });

  // A swipe across the picture steps to the next or the last one.
  let from = null;
  img.addEventListener("pointerdown", (e) => { from = { x: e.clientX, y: e.clientY }; });
  img.addEventListener("pointerup", (e) => {
    if (!from) return;
    const dx = e.clientX - from.x, dy = e.clientY - from.y;
    from = null;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) show(at + (dx < 0 ? 1 : -1));
  });
  img.addEventListener("pointercancel", () => { from = null; });
})();
