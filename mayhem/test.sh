#!/usr/bin/env bash
#
# docquery/mayhem/test.sh — RUN docquery's tests and emit a CTRF summary (exit 0 iff none failed).
#
# mayhem/run_tests.py asserts exact normalised word boxes, the text pdfplumber extracts from a generated PDF,
# the RGB preview of a PNG, and the exceptions raised for unsupported input / missing OCR. It runs through the
# /mayhem/docquery-tests ELF launcher (not python directly) so the verify-repo sabotage check, which neuters
# every non-system executable, makes it produce no RUNTESTS line and fail. It also runs upstream's offline
# pytest suite (tests/test_ocr_reader.py) through the /mayhem/docquery-pytest launcher. Excluded: test_web_driver.py
# (needs selenium + chrome, and network), test_end_to_end.py and test_classification_end_to_end.py (download HF models).
# build.sh built the launchers; this script never compiles.
set -uo pipefail
[ -n "${SOURCE_DATE_EPOCH:-}" ] || unset SOURCE_DATE_EPOCH

SRC="${SRC:-/mayhem}"
cd "$SRC"

# emit_ctrf <tool> <passed> <failed> [skipped] [pending] [other]
emit_ctrf() {
  local tool="$1" passed="$2" failed="$3" skipped="${4:-0}" pending="${5:-0}" other="${6:-0}"
  local tests=$(( passed + failed + skipped + pending + other ))
  cat > "${CTRF_REPORT:-$SRC/ctrf-report.json}" <<JSON
{
  "results": {
    "tool": { "name": "$tool" },
    "summary": {
      "tests": $tests,
      "passed": $passed,
      "failed": $failed,
      "pending": $pending,
      "skipped": $skipped,
      "other": $other
    }
  }
}
JSON
  printf 'CTRF {"results":{"tool":{"name":"%s"},"summary":{"tests":%d,"passed":%d,"failed":%d,"pending":%d,"skipped":%d,"other":%d}}}\n' \
    "$tool" "$tests" "$passed" "$failed" "$pending" "$skipped" "$other"
  [ "$failed" -eq 0 ]
}

for l in /mayhem/docquery-tests /mayhem/docquery-pytest; do
  if [ ! -x "$l" ]; then
    echo "FATAL: $l launcher missing — run mayhem/build.sh first" >&2
    emit_ctrf "docquery-kat+pytest" 0 1 0
    exit 2
  fi
done

PASSED=0; FAILED=0; SKIPPED=0
run_suite() {
  local launcher="$1" out rc line t p f s
  echo "=== running $launcher ==="
  out="$("$launcher" 2>&1)"; rc=$?
  echo "$out"
  line="$(printf '%s\n' "$out" | sed -n 's/^RUNTESTS //p' | head -1)"
  if [ -z "$line" ]; then
    # No summary line: the suite did not run (neutered launcher under the sabotage oracle, import error, crash).
    echo "no RUNTESTS summary line from $launcher (rc=$rc)" >&2
    FAILED=$((FAILED + 1)); return
  fi
  t=$(echo "$line" | sed -n 's/.*tests=\([0-9][0-9]*\).*/\1/p')
  p=$(echo "$line" | sed -n 's/.*passed=\([0-9][0-9]*\).*/\1/p')
  f=$(echo "$line" | sed -n 's/.*failed=\([0-9][0-9]*\).*/\1/p')
  s=$(echo "$line" | sed -n 's/.*skipped=\([0-9][0-9]*\).*/\1/p')
  : "${t:=0}" "${p:=0}" "${f:=0}" "${s:=0}"
  if [ "$t" -eq 0 ]; then
    echo "$launcher collected 0 tests" >&2
    FAILED=$((FAILED + 1)); return
  fi
  PASSED=$((PASSED + p)); FAILED=$((FAILED + f)); SKIPPED=$((SKIPPED + s))
  [ "$rc" -eq 0 ] || [ "$f" -gt 0 ] || FAILED=$((FAILED + 1))
}

run_suite /mayhem/docquery-tests
run_suite /mayhem/docquery-pytest

emit_ctrf "docquery-kat+pytest" "$PASSED" "$FAILED" "$SKIPPED"
