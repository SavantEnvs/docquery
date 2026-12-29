#!/usr/bin/env python3
"""Regenerate the committed seed corpora under mayhem/fuzz-*/testsuite (run by hand; output is committed)."""
import io
import os
import random
import struct

from PIL import Image, ImageDraw

from pdfmaker import make_pdf

here = os.path.dirname(os.path.abspath(__file__))


def put(target, name, data):
    d = os.path.join(here, target, "testsuite")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name), "wb") as f:
        f.write(data)


img = Image.new("RGB", (24, 16), "white")
ImageDraw.Draw(img).rectangle([3, 3, 18, 10], outline="black")
buf = io.BytesIO()
img.save(buf, "PDF")
put("fuzz-pdf", "image-only.pdf", buf.getvalue())
put("fuzz-pdf", "hello.pdf", make_pdf([("Hello", 20, 60), ("World", 80, 60)]))
put("fuzz-pdf", "two-lines.pdf", make_pdf([("Invoice 42", 10, 80), ("Total 9.99", 10, 20)], 300, 120))
put("fuzz-pdf", "zero-text.pdf", make_pdf([]))
for fmt, ext in [("PNG", "png"), ("JPEG", "jpg"), ("TIFF", "tiff"), ("GIF", "gif"), ("BMP", "bmp"), ("WEBP", "webp")]:
    b = io.BytesIO()
    img.save(b, fmt)
    put("fuzz-image", f"small.{ext}", b.getvalue())
pal = img.convert("P")
b = io.BytesIO()
pal.save(b, "PNG")
put("fuzz-image", "palette.png", b.getvalue())
random.seed(1)
for i in range(4):
    put("fuzz-boxes", f"seed{i}", bytes(random.randrange(256) for _ in range(64)))
