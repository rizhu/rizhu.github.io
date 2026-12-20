// Keeps a copy of every page and small image in the visitor's browser, so pages open
// without waiting for the network, even offline. It finds pages by following links
// from "/", so there is no list to maintain.
//
// Every visit shows the saved copy at once and fetches updates in the background.
// Reloading always gets the latest version.
//
// Do not just delete this file: browsers that have it would keep using it. To turn it
// off, replace everything here with:
//   self.addEventListener("install", () => self.skipWaiting());
//   self.addEventListener("activate", () => self.registration.unregister());

const CACHE = "site";
const isPage = (path) => path.endsWith("/");
// Full-size photos are too big to keep.
const isSmallFile = (path) => path === "/fast.js" ||
  (path.startsWith("/assets/") && !path.startsWith("/assets/gallery/"));

// Download one file and save it.
async function save(path) {
  // "no-cache" asks the server whether the file changed, which is cheap if it did not.
  const response = await fetch(path, { cache: "no-cache" });
  const cache = await caches.open(CACHE);
  if (response.ok) await cache.put(path, response.clone());
  else if (response.status === 404) await cache.delete(path);
  return response;
}

// Update every page and small image.
let updating;
function updateSite() {
  updating ??= (async () => {
    const seen = new Set();
    const visit = async (path) => {
      if (seen.has(path)) return;
      seen.add(path);
      const response = await save(path);
      if (!response.ok || !isPage(path)) return;
      const links = (await response.text()).matchAll(/(?:href|src)="(\/[^"#?]*)"/g);
      await Promise.allSettled([...links].map(([, link]) => link)
        .filter((link) => isPage(link) || isSmallFile(link)).map(visit));
    };
    await visit("/");
  })().finally(() => { updating = undefined; });
  return updating;
}

self.addEventListener("install", (event) => {
  self.skipWaiting();
  event.waitUntil(updateSite());
});
self.addEventListener("activate", (event) => event.waitUntil(clients.claim()));

self.addEventListener("fetch", (event) => {
  const { request } = event;
  const { origin, pathname } = new URL(request.url);
  if (request.method !== "GET" || origin !== location.origin ||
      !(isPage(pathname) || isSmallFile(pathname))) return;

  const opening = request.mode === "navigate";
  const reloading = opening && ["no-cache", "reload"].includes(request.cache);
  event.respondWith((async () => {
    const saved = await caches.match(pathname);
    if (saved && !reloading) return saved;
    try {
      return await save(pathname);
    } catch (error) {
      if (saved) return saved; // offline
      throw error;
    }
  })());
  if (opening) event.waitUntil(updateSite().catch(() => {}));
});
