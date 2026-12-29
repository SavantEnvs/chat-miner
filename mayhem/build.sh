#!/usr/bin/env bash
#
# mayhem/build.sh — build chat-miner's fuzz targets. Pure-Python project: the harnesses are Atheris scripts
# (mayhem/fuzz_*.py) run by the venv at /opt/toolchains/python/venv, which the Dockerfile fills from a wheelhouse at
# /opt/toolchains/python/wheelhouse. Nothing is fetched here, so re-running it offline works. Each target's ELF is a
# tiny C launcher (mayhem/launcher.c) that execs the venv python on its harness, since Mayhem wants an ELF cmd:.
set -euo pipefail

[ -n "${SOURCE_DATE_EPOCH:-}" ] || unset SOURCE_DATE_EPOCH
: "${SANITIZER_FLAGS=-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer}"
: "${DEBUG_FLAGS:=-g -gdwarf-3}"
: "${CC:=clang}" ; : "${CXX:=clang++}"
: "${MAYHEM_JOBS:=$(nproc)}"
export SANITIZER_FLAGS DEBUG_FLAGS CC CXX MAYHEM_JOBS

cd "$SRC"
PY=/opt/toolchains/python/venv/bin/python3

# The dependency closure is in the image's venv; fail loudly if it is not (build.sh must not install anything).
"$PY" -c 'import atheris, polars, pandas, dateutil, tqdm, numpy, matplotlib, wordcloud, pytest' \
  || { echo "venv at /opt/toolchains/python/venv is missing dependencies (Dockerfile builds it)" >&2; exit 1; }
"$PY" -c 'import chatminer' || { echo "chatminer is not importable from $SRC" >&2; exit 1; }

# The project is Python, so $SANITIZER_FLAGS / $DEBUG_FLAGS instrument and carry DWARF 3 in the C launchers
# (and the leak hook) only.
$CXX $SANITIZER_FLAGS $DEBUG_FLAGS -c "$SRC/mayhem/lsan_off.cc" -o /tmp/lsan_off.o
for h in "$SRC"/mayhem/fuzz_*.py; do
  base=$(basename "$h" .py)
  chmod +x "$h"
  $CC $SANITIZER_FLAGS $DEBUG_FLAGS -DHARNESS="\"$h\"" "$SRC/mayhem/launcher.c" /tmp/lsan_off.o \
    -o "/mayhem/${base//_/-}"
done
