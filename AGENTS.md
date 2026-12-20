Read [EDITING.md](EDITING.md) first.

- Richard edits the HTML by hand, and it is deliberately bare. Match the pages as
  they are, change only what was asked, and don't undo his edits.
- Don't add a build step, frameworks, or more CSS.
- Speed comes first. The only JavaScript is `fast.js` and `sw.js`, which make pages
  open instantly. Every page except `404.html` loads `fast.js` and has the
  `speculationrules` line. Don't delete `sw.js`; its comments say how to turn it off.
- Keep each page under 14 KB gzipped (one network round trip), with CSS inline and a
  `width` and `height` on every image.
- Don't recompress photos in `assets/gallery`. Several contain HDR data that most
  tools silently drop.
- Add photos only with `./add-photo.py`. It strips GPS coordinates, which must
  never be published.
- The photo scripts depend on the HTML structure of `photography/index.html`. If you
  change it, update them too.
