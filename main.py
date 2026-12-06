#!/usr/bin/env python3
"""Write one original cat illustration to entry.png in the output folder.

The picture is a hand-painted-style illustration (not a photograph) stored
next to this file in assets/. The program copies its exact bytes to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png) and reads the
result back to confirm it. Standard library only, no network, no arguments.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET_PATH = os.path.join(HERE, "assets", "cat.jpg")
OUTPUT_NAME = "entry.png"
DEFAULT_OUTPUT_DIR = "/output"
MAX_BYTES = 1048576  # 1 MiB gate

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
PNG_END = b"IEND\xaeB`\x82"
JPEG_MAGIC = b"\xff\xd8\xff"
JPEG_END = b"\xff\xd9"


def image_kind(data):
    """Return 'png' or 'jpeg' for a whole image, or None."""
    if data.startswith(PNG_MAGIC) and data.endswith(PNG_END):
        return "png"
    if data.startswith(JPEG_MAGIC) and data.rstrip(b"\x00").endswith(JPEG_END):
        return "jpeg"
    return None


def load_asset(path):
    """Read the asset and check it before anything is written."""
    if not os.path.isfile(path):
        raise RuntimeError("asset not found: %s" % path)
    with open(path, "rb") as handle:
        data = handle.read()
    if not data:
        raise RuntimeError("asset is empty")
    if len(data) > MAX_BYTES:
        raise RuntimeError("asset is %d bytes, over the %d byte limit" % (len(data), MAX_BYTES))
    kind = image_kind(data)
    if kind is None:
        raise RuntimeError("asset is not a whole PNG or JPEG")
    return data, kind


def write_entry(out_dir, data):
    """Write the bytes to entry.png and confirm them by reading back."""
    os.makedirs(out_dir, exist_ok=True)  # never chmod/chown the output folder
    target = os.path.join(out_dir, OUTPUT_NAME)
    with open(target, "wb") as handle:
        handle.write(data)
        handle.flush()
    with open(target, "rb") as handle:
        written = handle.read()
    if written != data:
        raise RuntimeError("read-back of %s does not match the asset" % target)
    return target


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    try:
        data, kind = load_asset(ASSET_PATH)
        target = write_entry(out_dir, data)
    except (RuntimeError, OSError) as error:
        print("error: %s" % error, file=sys.stderr)
        return 1
    print("wrote %s (%s, %d bytes)" % (target, kind, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
