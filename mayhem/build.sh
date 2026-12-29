#!/usr/bin/env bash
#
# mayhem/build.sh — build the ELF launchers for the Atheris harnesses and the test runner.
# docquery is pure Python: the harnesses import it from /mayhem/src (PYTHONPATH-style, see the harness
# header), so edits to the source take effect without a reinstall. The Python dependencies (atheris,
# pdfplumber, pdf2image, Pillow, ...) and poppler-utils are installed system-wide by the Dockerfile
# (network + root); this script only compiles launchers, so it is idempotent and air-gapped.
set -euo pipefail
[ -n "${SOURCE_DATE_EPOCH:-}" ] || unset SOURCE_DATE_EPOCH

SRC="${SRC:-/mayhem}"
cd "$SRC"
: "${CC:=clang}"
: "${DEBUG_FLAGS:=-g -gdwarf-3}"
# docquery has no compiled code of its own and the launchers are pure exec() shims, so $SANITIZER_FLAGS is
# not applied to them (it would only instrument the wrapper, never the fuzzed Python); DWARF<=3 is.
echo "SANITIZER_FLAGS=${SANITIZER_FLAGS:-<unset>} (not applied to the exec shims) DEBUG_FLAGS=$DEBUG_FLAGS"

build_launcher() {
  local out="$1" script="$2"
  $CC $DEBUG_FLAGS -O1 -DPY_SCRIPT="\"$script\"" -o "$SRC/$out" mayhem/launcher.c
  chmod +x "$SRC/$out"
}

build_launcher fuzz-pdf    "$SRC/mayhem/fuzz_pdf.py"
build_launcher fuzz-image  "$SRC/mayhem/fuzz_image.py"
build_launcher fuzz-boxes  "$SRC/mayhem/fuzz_boxes.py"
build_launcher docquery-tests "$SRC/mayhem/run_tests.py"
build_launcher docquery-pytest "$SRC/mayhem/run_pytest.py"
ls -la fuzz-pdf fuzz-image fuzz-boxes docquery-tests docquery-pytest
