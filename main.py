"""Deliver entry.png for the make.fun news-image-20261127 bounty.

Validates the PNG this repository holds (every chunk's CRC, 1024x1024 IHDR,
IEND last, IDAT stream decodes, at most 1 MiB) and copies it unchanged to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output). Standard library only,
no network, deterministic: the same bytes every run.
"""
import os
import struct
import sys
import zlib

MAX_BYTES = 1048576


def read_png(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    pos = 8
    chunks = []
    idat = b""
    width = height = None
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("truncated chunk header")
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            raise ValueError("truncated chunk " + ctype.decode("latin-1"))
        body = data[pos + 8:pos + 8 + length]
        crc = struct.unpack(">I", data[pos + 8 + length:end])[0]
        if zlib.crc32(ctype + body) & 0xFFFFFFFF != crc:
            raise ValueError("bad CRC in chunk " + ctype.decode("latin-1"))
        chunks.append(ctype)
        if ctype == b"IHDR":
            if chunks[0] != b"IHDR" or chunks.count(b"IHDR") > 1:
                raise ValueError("IHDR must be the first chunk and appear once")
            width, height = struct.unpack(">II", body[:8])
        elif ctype == b"IDAT":
            idat += body
        pos = end
    if chunks[-1] != b"IEND":
        raise ValueError("IEND is not the last chunk")
    if pos != len(data):
        raise ValueError("trailing bytes after IEND")
    if (width, height) != (1024, 1024):
        raise ValueError("IHDR is %sx%s, must be 1024x1024" % (width, height))
    zlib.decompress(idat)  # proves the image data itself is intact
    if len(data) > MAX_BYTES:
        raise ValueError("entry.png is %d bytes, over 1 MiB" % len(data))
    return data


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    data = read_png(os.path.join(here, "entry.png"))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)
    with open(out_path, "rb") as f:
        if f.read() != data:
            raise ValueError("output copy differs from entry.png")
    print("entry.png OK: %d bytes, 1024x1024, copy verified" % len(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
