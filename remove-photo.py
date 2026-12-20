#!/usr/bin/env python3
"""Remove photos from the photography page.

    ./remove-photo.py                        list the photos
    ./remove-photo.py lake.jpg               remove one (asks first)
    ./remove-photo.py lake.jpg peak.jpg ...  remove several (asks once)

Deletes each photo's block in photography/index.html, with any quote under it,
and both the full-size and small image files. If any name is not on the page,
nothing is removed.
"""

import os
import re
import sys

PAGE = "photography/index.html"
# One photo: a <div> that starts with a link into assets/gallery.
BLOCK = re.compile(r'<div>\s*<p>\s*<a href="/(assets/gallery/([^"]+))"><img src="/([^"]+)"'
                   r'.*?</div>\n*', re.S)

if "-h" in sys.argv or "--help" in sys.argv:
    sys.exit(__doc__)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
with open(PAGE, encoding="utf-8") as page:
    text = page.read()
photos = list(BLOCK.finditer(text))


def caption(photo):
    words = re.sub(r"<[^>]+>", "", photo[0].split("<br>", 1)[-1].split("</p>")[0])
    return " ".join(words.split())


def listing(some):
    return "\n".join("  %-20s %s" % (photo[2], caption(photo)) for photo in some)


if len(sys.argv) == 1:
    print(listing(photos))
    sys.exit()

# "lake.jpg", "lake" and "assets/gallery/lake.jpg" all work, in any case.
chosen = []
wrong = []
for name in sys.argv[1:]:
    wanted = os.path.basename(name).lower()
    matches = [photo for photo in photos
               if wanted in (photo[2].lower(), os.path.splitext(photo[2])[0].lower())]
    if len(matches) != 1:
        wrong.append("%s photos called %s." % (len(matches) or "No", name))
    elif matches[0] not in chosen:
        chosen.append(matches[0])
if wrong:
    sys.exit("%s\nNothing was removed. These are on the page:\n%s"
             % ("\n".join(wrong), listing(photos)))

print(listing(chosen) + "\n")
try:
    answer = input("Remove %s and delete the image files? [y/N] "
                   % ("this photo" if len(chosen) == 1
                      else "these %d photos" % len(chosen)))
except (EOFError, KeyboardInterrupt):
    answer = ""
if answer.strip().lower() not in ("y", "yes"):
    sys.exit("Nothing was removed.")

# From the bottom of the page up, so earlier positions stay correct.
for photo in sorted(chosen, key=lambda photo: photo.start(), reverse=True):
    text = text[:photo.start()] + text[photo.end():]
with open(PAGE, "w", encoding="utf-8") as page:
    page.write(text)

for photo in chosen:
    for path in (photo[1], photo[3]):
        if "/" + path in text:
            print("Kept %s, which the page still uses." % path)
        elif os.path.exists(path):
            os.remove(path)
    print("Removed " + photo[2])
