#!/usr/bin/env python3
"""Atheris harness: Document._generate_document_output (word-box normalisation, LayoutLM style).

Callers hand it per-page words and boxes straight from an OCR reader / pdfplumber, plus the page size.
Preconditions taken from the callers: one box per word (the reader contract; the function asserts it), and
a page size of at least 1x1 (ImageDocument passes PIL's width/height, which are never 0).
"""
import sys

import atheris

sys.path.insert(0, "/mayhem/src")

with atheris.instrument_imports(include=["docquery"]):
    from PIL import Image

    from docquery.document import Document

IMAGE = Image.new("RGB", (1, 1))


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    pages = fdp.ConsumeIntInRange(0, 3)
    words_by_page, boxes_by_page, dims = [], [], []
    for _ in range(pages):
        n = fdp.ConsumeIntInRange(0, 8)
        words_by_page.append([fdp.ConsumeUnicodeNoSurrogates(8) for _ in range(n)])
        boxes_by_page.append(
            [
                [fdp.ConsumeFloatInRange(-1e6, 1e6) if fdp.ConsumeBool() else fdp.ConsumeIntInRange(-5000, 5000)
                 for _ in range(4)]
                for _ in range(n)
            ]
        )
        dims.append((fdp.ConsumeIntInRange(1, 100000), fdp.ConsumeIntInRange(1, 100000)))
    out = Document._generate_document_output([IMAGE] * pages, words_by_page, boxes_by_page, dims)
    for _, word_boxes in out["image"]:
        for _, box in word_boxes:
            assert all(0 <= c <= 1000 for c in box)


def main():
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
