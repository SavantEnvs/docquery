#!/usr/bin/env python3
"""Atheris harness: docquery.document.PDFDocument on untrusted PDF bytes.

Drives the same calls `load_document` makes for a PDF: pdfplumber/pdfminer parsing + word extraction,
pdf2image (poppler pdftoppm) rendering, and the box normalisation. DummyOCRReader is the library's own
reader for "no OCR installed"; pages with no embedded text ask it for OCR and it raises NoOCRReaderFound,
which is the documented outcome and not a bug.
"""
import sys

import atheris

sys.path.insert(0, "/mayhem/src")

with atheris.instrument_imports(include=["docquery", "pdfplumber", "pdfminer", "pdf2image"]):
    from docquery.document import PDFDocument
    from docquery.ocr_reader import DummyOCRReader, NoOCRReaderFound

    import pdf2image.exceptions
    import pdfplumber.utils.exceptions

READER = DummyOCRReader()


def TestOneInput(data):
    doc = PDFDocument(bytes(data), ocr_reader=READER, use_embedded_text=True)
    try:
        doc.context
        doc.preview
    except NoOCRReaderFound:
        pass
    except (
        pdf2image.exceptions.PDFPageCountError,
        pdf2image.exceptions.PDFSyntaxError,
        pdf2image.exceptions.PDFInfoNotInstalledError,
        pdf2image.exceptions.PDFPopplerTimeoutError,
        pdfplumber.utils.exceptions.PdfminerException,  # pdfplumber wraps every pdfminer parse error
        ValueError,  # docquery: pdfplumber/pdf2image page-count mismatch; pdfminer: bad structure
    ):
        return -1


def main():
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
