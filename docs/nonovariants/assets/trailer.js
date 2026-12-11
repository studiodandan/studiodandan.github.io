// The trailer: the page shows its own poster, and only a click loads YouTube's player in its place
// (youtube-nocookie.com, playing at once). With a modifier key the link opens YouTube as usual.
(() => {
  for (const box of document.querySelectorAll(".yt")) {
    const link = box.querySelector(".yt-play");
    link.addEventListener("click", (e) => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.button !== 0) return;
      e.preventDefault();
      const frame = document.createElement("iframe");
      frame.src = `https://www.youtube-nocookie.com/embed/${box.dataset.id}?autoplay=1&rel=0&playsinline=1`;
      frame.title = box.dataset.title;
      frame.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
      frame.allowFullscreen = true;
      frame.referrerPolicy = "strict-origin-when-cross-origin";
      link.replaceWith(frame);
      frame.focus();
    });
  }
})();
