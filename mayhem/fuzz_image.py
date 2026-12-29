#!/usr/bin/env python3
"""Atheris harness: docquery.document.load_document on an untrusted image file.

load_document takes a path, so the fuzz bytes go to a temp file (no extension: mimetypes finds no type, so
load_document takes the image branch exactly as it does for any non-PDF/non-HTML file). `.preview` forces a
full Pillow decode and RGB conversion; `.context` runs the OCR step (DummyOCRReader raises
NoOCRReaderFound, the documented outcome).
"""
import os
import sys
import tempfile

import atheris

sys.path.insert(0, "/mayhem/src")

with atheris.instrument_imports(include=["docquery", "PIL"]):
    from PIL import Image

    from docquery.document import UnsupportedDocument, load_document
    from docquery.ocr_reader import NoOCRReaderFound


def TestOneInput(data):
    fd, path = tempfile.mkstemp(prefix="docquery-img-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        try:
            doc = load_document(path, ocr_reader="dummy")
            doc.preview
            doc.context
        except (UnsupportedDocument, NoOCRReaderFound):
            return -1
        except (OSError, SyntaxError, ValueError, EOFError, Image.DecompressionBombError):
            # Pillow's documented rejections of truncated/corrupt/oversized images
            return -1
    finally:
        os.unlink(path)


def main():
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
