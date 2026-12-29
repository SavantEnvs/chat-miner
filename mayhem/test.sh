#!/usr/bin/env bash
#
# mayhem/test.sh — RUN chat-miner's own pytest suite (test/): parsers are checked against golden JSON targets and the
# visualisations against smoke tests. The python is the venv's COPY of the interpreter (not a symlink to /usr/bin), so
# the sabotage check's neutered-binary run really stops it and the count below drops to zero.
set -uo pipefail
: "${MAYHEM_JOBS:=$(nproc)}"
cd "$SRC"
PY=/opt/toolchains/python/venv/bin/python3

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

out=$(MPLBACKEND=Agg "$PY" -m pytest test -q -p no:cacheprovider 2>&1)
echo "$out" | tail -15
count() { echo "$out" | tail -1 | grep -oE "[0-9]+ $1" | grep -oE '^[0-9]+' || echo 0; }
passed=$(count passed); failed=$(( $(count failed) + $(count error) )); skipped=$(count skipped)
if [ $(( passed + failed + skipped )) -eq 0 ]; then failed=1; fi   # pytest did not run: that is a failure
emit_ctrf pytest "$passed" "$failed" "$skipped"
