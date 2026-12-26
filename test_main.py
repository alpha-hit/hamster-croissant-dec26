#!/usr/bin/env python3
"""Checks that main.py produces a valid entry.png within the gate limits."""
import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def png_dimensions(path):
    with open(path, "rb") as fh:
        header = fh.read(24)
    assert header[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG file"
    assert header[12:16] == b"IHDR", "missing IHDR chunk"
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
        result = subprocess.run(
            [sys.executable, os.path.join(HERE, "main.py")],
            env=env, capture_output=True, text=True, timeout=120,
        )
        assert result.returncode == 0, f"main.py failed:\n{result.stdout}\n{result.stderr}"
        entry = os.path.join(tmp, "entry.png")
        assert os.path.isfile(entry), "entry.png was not created"
        size = os.path.getsize(entry)
        assert size <= 1024 * 1024, f"entry.png is {size} bytes, over 1 MiB"
        width, height = png_dimensions(entry)
        assert width <= 1024 and height <= 1024, f"entry.png is {width}x{height}, over 1024x1024"
        print(f"PASS: entry.png {width}x{height}, {size} bytes")


if __name__ == "__main__":
    main()
