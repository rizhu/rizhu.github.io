# Editing richardhu.org

Plain HTML files. There is no build step: what is in this folder is the website.

| To change            | Edit                      |
| -------------------- | ------------------------- |
| Home page            | `index.html`              |
| Photos               | `photography/index.html`  |
| List of blog posts   | `blog/index.html`         |
| A blog post          | `blog/<name>/index.html`  |
| Page for bad links   | `404.html`                |

Then publish:

```bash
git add -A
git commit -m "what changed"
git push
```

It is live a minute or so later. If you still see the old version, reload the page:
browsers show their saved copy first and update it in the background. To look before
publishing, run `./preview.py`.

## Add a photo

```bash
./add-photo.py ~/Desktop/lake.jpg "Some Lake" "Sierra Nevada, CA"
```

The photo can be anywhere on your computer. Leave out the title and place to fill
them in on the page yourself.

Photos run left to right, as many per row as fit the window, and a new one goes
first. Move a photo by moving its `<div>…</div>` block. To add a quote, put a
`<blockquote>…</blockquote>` just before that block's `</div>`. Always add
photos this way: it removes the GPS coordinates and makes the small version that
keeps the page fast.

## Remove photos

```bash
./remove-photo.py                      # list the photos
./remove-photo.py lake.jpg             # remove one
./remove-photo.py lake.jpg peak.jpg    # remove several
```

It asks once, then deletes each caption, any quote under it, and both image
files. If a name is wrong, it removes nothing.

## Add a blog post

1. Copy the folder `blog/move-semantics` to `blog/<name>`, and replace the text
   and the `<title>`. The description line can go.
2. Copy an entry in `blog/index.html`, point it at `/blog/<name>/`, and change the
   title and date.

In code samples write `&lt;` for `<` and `&amp;` for `&`. Equations are MathML;
any LaTeX-to-MathML converter produces it.

## Change the menu

The menu is the `<nav>` at the top of every page except `404.html`. Change it in
each one.

## Do not delete

`CNAME` points richardhu.org here, and `.nojekyll` tells GitHub Pages to serve
the files as they are.

`sw.js` must not simply be deleted either. The comments in it explain how to turn it
off.

## Why it is fast

- Each page arrives in one network round trip: tiny HTML, with its CSS inside.
- Chrome and Edge load the linked pages in the background before you click.
- `sw.js` saves the whole site (not full-size photos) in the visitor's browser, so
  later pages open without the network, even offline.
- `fast.js` follows links on mouse down, and starts loading a full-size photo when the
  mouse rests on it.
- Small photos are AVIF, about half the size of JPEG, with their size declared so
  nothing jumps.
