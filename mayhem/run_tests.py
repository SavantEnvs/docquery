#!/usr/bin/env python3
"""Known-answer tests for docquery's document loading (no ML models, no OCR engine, no network).

Prints `RUNTESTS tests=N passed=P failed=F skipped=0` for mayhem/test.sh, which maps it to CTRF.
"""
import os
import sys
import tempfile

sys.path.insert(0, "/mayhem/src")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image

from docquery.document import Document, ImageDocument, PDFDocument, UnsupportedDocument, load_document
from docquery.ocr_reader import DummyOCRReader, NoOCRReaderFound
from pdfmaker import make_pdf

READER = DummyOCRReader()
TESTS = []


def test(f):
    TESTS.append(f)
    return f


def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    return False


@test
def normalize_boxes_known_answer():
    img = Image.new("RGB", (100, 50))
    out = Document._generate_document_output(
        [img], [["a", "b", "c"]], [[[0, 0, 50, 25], [100, 50, 200, 100], [-10, 5, 10, 40]]], [(100, 50)]
    )
    page_img, word_boxes = out["image"][0]
    assert page_img is img
    assert word_boxes == [("a", [0, 0, 500, 500]), ("b", [1000, 1000, 1000, 1000]), ("c", [0, 100, 100, 800])], word_boxes


@test
def normalize_boxes_checks_lengths():
    img = Image.new("RGB", (10, 10))
    assert raises(AssertionError, lambda: Document._generate_document_output([img], [["a"]], [[]], [(10, 10)]))
    assert raises(AssertionError, lambda: Document._generate_document_output([img], [], [], [(10, 10)]))


@test
def pdf_embedded_text_words_and_boxes():
    pdf = make_pdf([("Hello", 20, 60), ("World", 100, 30)])
    doc = PDFDocument(pdf, ocr_reader=READER, use_embedded_text=True)
    pages = doc.context["image"]
    assert len(pages) == 1
    image, word_boxes = pages[0]
    assert [w for w, _ in word_boxes] == ["Hello", "World"], word_boxes
    (_, hello), (_, world) = word_boxes
    assert hello[0] == 100 and world[0] == 500, (hello, world)  # x0 / page width 200 * 1000
    assert hello[1] < world[1], "Hello is drawn above World"
    assert all(0 <= c <= 1000 for b in (hello, world) for c in b)
    assert image.size[0] > 0 and image.mode == "RGB"
    assert len(doc.preview) == 1


@test
def pdf_without_text_needs_ocr():
    doc = PDFDocument(make_pdf([]), ocr_reader=READER, use_embedded_text=True)
    assert raises(NoOCRReaderFound, lambda: doc.context)
    # embedded text can be ignored on request: then even a text PDF asks for OCR
    doc = PDFDocument(make_pdf([("Hello", 20, 60)]), ocr_reader=READER, use_embedded_text=False)
    assert raises(NoOCRReaderFound, lambda: doc.context)


@test
def image_document_preview_and_ocr():
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "x.png")
        Image.new("RGBA", (30, 20), (255, 0, 0, 255)).save(path)
        doc = load_document(path, ocr_reader="dummy")
        assert isinstance(doc, ImageDocument)
        prev = doc.preview
        assert len(prev) == 1 and prev[0].size == (30, 20) and prev[0].mode == "RGB"
        assert prev[0].getpixel((0, 0)) == (255, 0, 0)
        assert raises(NoOCRReaderFound, lambda: doc.context)


@test
def load_document_dispatch_and_errors():
    with tempfile.TemporaryDirectory() as d:
        pdf = os.path.join(d, "x.pdf")
        with open(pdf, "wb") as f:
            f.write(make_pdf([("Hi", 10, 10)]))
        assert isinstance(load_document(pdf, ocr_reader="dummy"), PDFDocument)
        junk = os.path.join(d, "x.bin")
        with open(junk, "wb") as f:
            f.write(b"not an image")
        assert raises(UnsupportedDocument, lambda: load_document(junk, ocr_reader="dummy"))
        assert raises(NoOCRReaderFound, lambda: load_document(junk, ocr_reader="nope"))


def main():
    passed = failed = 0
    for t in TESTS:
        try:
            t()
            passed += 1
            print(f"PASS {t.__name__}")
        except Exception as e:  # noqa
            failed += 1
            print(f"FAIL {t.__name__}: {type(e).__name__}: {e}")
    print(f"RUNTESTS tests={passed + failed} passed={passed} failed={failed} skipped=0")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
