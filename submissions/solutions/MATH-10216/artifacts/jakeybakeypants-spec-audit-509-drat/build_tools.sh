#!/usr/bin/env bash
# Build the pinned SAT solver and proof checker used for results.json into ./tools (or $1).
set -euo pipefail
DEST="${1:-./tools}"
mkdir -p "$DEST" && cd "$DEST"
CADICAL_COMMIT=e4d9bd93af444c6575a908a24da2c4130cb2a1c7   # CaDiCaL 3.1.0, 2026-11-20
DRATTRIM_COMMIT=2e3b2dc0ecf938addbd779d42877b6ed69d9a985  # drat-trim, 2024-11-25
fetch() { # repo dir commit
  [ -d "$2" ] || { mkdir "$2"; git -C "$2" init -q; git -C "$2" remote add origin "$1"; }
  git -C "$2" fetch -q --depth 1 origin "$3" && git -C "$2" checkout -q FETCH_HEAD
}
fetch https://github.com/arminbiere/cadical.git cadical "$CADICAL_COMMIT"
fetch https://github.com/marijnheule/drat-trim.git drat-trim "$DRATTRIM_COMMIT"
(cd cadical && ./configure >/dev/null && make -j2 >/dev/null)
(cd drat-trim && make >/dev/null 2>&1)
cadical/build/cadical --version
ls -l drat-trim/drat-trim
