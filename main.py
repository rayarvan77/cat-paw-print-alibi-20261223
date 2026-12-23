#!/usr/bin/env python3
"""The Paw Prints Say Otherwise.

Entry for the make.fun bounty "The Cat Clearly Did Not Knock Over That Mug".
The picture this program ships was composed around one argument: the cat's
face pleads innocent while the coffee paw prints on the table testify
against it. The program's job is deliberately boring and deterministic --
take the artwork that sits beside this file, prove it is exactly the
1024x1024 frame the gate asks for, and place its bytes at /output/entry.png
without touching a single pixel on the way.

Only the Python standard library is used, so the entry runs the same in the
grader's pinned Python 3.13 sandbox as it does on a laptop.
"""

import hashlib
import os
import struct
import sys

# The artwork: a 1024x1024 JPEG (the gate accepts PNG or JPEG bytes at the
# entry.png path). It lives next to main.py inside the repository.
ARTWORK_NAME = "entry.jpg"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576  # the gate's 1 MiB ceiling


def jpeg_dimensions(data):
    """Read (width, height) from a JPEG byte string, stdlib only.

    Walks the marker segments until a Start-Of-Frame marker (0xC0-0xCF,
    excluding the non-frame markers 0xC4, 0xC8 and 0xCC) and reads the
    frame size out of it. Returns None if the bytes are not a JPEG.
    """
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return None
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        segment_length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + segment_length
    return None


def load_artwork():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, ARTWORK_NAME)
    with open(path, "rb") as handle:
        return handle.read()


def check_frame(data):
    """Refuse to ship anything the gate would refuse."""
    if not data:
        raise SystemExit("artwork file is empty")
    if len(data) > MAX_BYTES:
        raise SystemExit(f"artwork is {len(data)} bytes, over the 1 MiB gate")
    size = jpeg_dimensions(data)
    if size is None:
        raise SystemExit("artwork is not a readable JPEG")
    if size != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(f"artwork is {size[0]}x{size[1]}, gate wants 1024x1024")
    return size


def output_path():
    """The grader collects /output/entry.png; fall back locally."""
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output/entry.png"
    local = os.path.join(os.getcwd(), "output")
    os.makedirs(local, exist_ok=True)
    return os.path.join(local, "entry.png")


def main():
    data = load_artwork()
    width, height = check_frame(data)
    destination = output_path()
    with open(destination, "wb") as handle:
        handle.write(data)
    fingerprint = hashlib.sha256(data).hexdigest()[:16]
    print(f"wrote {destination}: {width}x{height}, {len(data)} bytes")
    print(f"evidence fingerprint sha256:{fingerprint}...")
    print("the cat maintains its innocence; the paw prints disagree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
