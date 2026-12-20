#!/usr/bin/env python3
"""Add a photo to the top of the photography page.

    ./add-photo.py ~/Desktop/lake.jpg "Some Lake" "Sierra Nevada, CA"
    ./add-photo.py ~/Desktop/lake.jpg

The photo can be anywhere on this computer; the original is left alone. Without
a title and place, the page gets "TITLE, PLACE" for you to fill in.

Copies the photo into assets/gallery, removes its GPS coordinates, makes the
small version the page shows, and adds it to photography/index.html. To reorder
photos or change a caption, edit that file. Needs a Mac and exiftool.
"""

import html
import os
import re
import shutil
import subprocess
import sys
import tempfile

MARKER = "<!-- add-photo.py puts new photos here -->\n"


def run(*command):
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


if len(sys.argv) not in (2, 4):
    sys.exit(__doc__)
source, title, place = (sys.argv[1:] + ["TITLE", "PLACE"])[:3]
source = os.path.abspath(os.path.expanduser(source))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

name, extension = os.path.splitext(os.path.basename(source))
name = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "photo"
extension = extension.lower()
keep = extension in (".jpg", ".jpeg", ".png")  # anything else, like HEIC, becomes JPEG
photo = "assets/gallery/" + name + (extension if keep else ".jpg")
thumb = "assets/thumbs/gallery/" + name + ".avif"

with open("photography/index.html", encoding="utf-8") as page:
    text = page.read()

if not shutil.which("exiftool"):
    sys.exit("exiftool is needed to remove GPS coordinates: brew install exiftool")
if not os.path.isfile(source):
    sys.exit("No such file: " + source)
if os.path.exists(photo) or os.path.exists(thumb):
    sys.exit("There is already a photo called %s. Rename yours first." % name)
if text.count(MARKER) != 1:
    sys.exit("photography/index.html has lost this line: " + MARKER)

scratch = tempfile.mkdtemp()
try:
    if keep:
        shutil.copyfile(source, photo)
    else:
        run("sips", "-s", "format", "jpeg", source, "--out", photo)
    run("exiftool", "-overwrite_original", "-gps:all=", "-xmp:gps*=", photo)
    if run("exiftool", "-GPSLatitude", "-GPSLongitude", "-GPSPosition", photo).strip():
        raise RuntimeError("could not remove the GPS coordinates")

    width, height, turn = map(int, run("exiftool", "-n", "-s3", "-f", "-ImageWidth",
                                       "-ImageHeight", "-Orientation", photo)
                              .replace("-", "1").split())
    if turn >= 5:  # phones store portrait photos sideways
        width, height = height, width

    # 640 pixels, shown at 320, stays sharp on good screens. AVIF is half the size of JPEG.
    # Browsers ignore the "turn me" note in AVIFs, so turn the picture itself.
    degrees = {3: "180", 6: "90", 8: "270"}.get(turn)
    upright = photo
    if degrees:
        upright = os.path.join(scratch, "upright.png")
        run("sips", "-s", "format", "png", "-r", degrees, photo, "--out", upright)
        run("exiftool", "-overwrite_original", "-Orientation=", upright)
    # Firefox cannot show AVIFs with an odd height, so round to an even one.
    even = 2 * round(640 * height / width / 2)
    # Chrome cannot show black-and-white AVIFs, so those are converted to color first.
    gray = "Gray" in run("sips", "-g", "space", photo)
    color = ["-m", "/System/Library/ColorSync/Profiles/sRGB Profile.icc"] if gray else []
    run("sips", "-s", "format", "avif", "-s", "formatOptions", "60",
        "--resampleHeightWidth", str(even), "640", *color, upright, "--out", thumb)
except (subprocess.CalledProcessError, RuntimeError) as error:
    for leftover in (photo, thumb):
        if os.path.exists(leftover):
            os.remove(leftover)
    sys.exit("Nothing was added: %s" % (getattr(error, "stderr", "") or error))
finally:
    shutil.rmtree(scratch)

block = """
<div>
<p>
<a href="/%s"><img src="/%s" width="320" height="%d" alt="%s"></a><br>
%s, %s
</p>
</div>
""" % (photo, thumb, round(320 * height / width), html.escape(title),
       html.escape(title, quote=False), html.escape(place, quote=False))

with open("photography/index.html", "w", encoding="utf-8") as page:
    page.write(text.replace(MARKER, MARKER + block))
print("Added %s to the top of photography/index.html" % photo)
if len(sys.argv) == 2:
    print("Now open that file and replace TITLE (twice) and PLACE.")
