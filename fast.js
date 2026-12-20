// Makes the site feel instant. Nothing depends on it: without it, links just work.
(() => {
  const saveData = navigator.connection?.saveData;

  // Keep a copy of the whole site in the browser (see sw.js). Not while previewing.
  if ("serviceWorker" in navigator && location.hostname !== "localhost" && !saveData) {
    const start = () => navigator.serviceWorker.register("/sw.js").catch(() => {});
    if (document.readyState === "complete") start();
    else addEventListener("load", start);
  }

  // Follow a link when the mouse button goes down, not when it comes back up.
  let pressed;
  addEventListener("mousedown", (event) => {
    pressed = undefined;
    if (event.button || event.detail > 1 || event.ctrlKey || event.metaKey ||
        event.shiftKey || event.altKey) return;
    const link = event.target.closest("a[href]");
    if (!link || link.origin !== location.origin || link.hash || link.target ||
        link.href === location.href) return;
    pressed = link;
    location.href = link.href;
  });
  // The click that follows would only start the same page load again.
  addEventListener("click", (event) => {
    if (pressed && event.detail && pressed.contains(event.target)) event.preventDefault();
    pressed = undefined;
  });

  // Start downloading a full-size photo when the mouse rests on it; stop if it leaves.
  if (!saveData) {
    addEventListener("pointerover", (event) => {
      const link = event.pointerType === "mouse" &&
        event.target.closest('a[href^="/assets/gallery/"]');
      if (!link) return;
      const photo = new Image();
      const timer = setTimeout(() => { photo.src = link.href; }, 65);
      link.addEventListener("pointerout", () => {
        clearTimeout(timer);
        if (!photo.complete) photo.src = "";
      }, { once: true });
    });
  }
})();
