#!/usr/bin/env bash
# Builds the three external tools the certificate pipeline uses, at pinned commits.
# Usage: ./build_tools.sh <empty-dir>     then: export PROPB_TOOLS=<that dir>
# Needs git, gcc, make. About 1 to 3 minutes.
set -euo pipefail
D="${1:?give a directory to build in}"
mkdir -p "$D"; cd "$D"
get() { # url commit dir
  if [ ! -d "$3" ]; then git init -q "$3"; (cd "$3" && git remote add origin "$1"); fi
  (cd "$3" && git fetch -q --depth 1 origin "$2" && git checkout -q FETCH_HEAD)
}
get https://github.com/arminbiere/kissat.git      8af8e56f174b778aef3aa45af9f739b2a5f492c2 kissat
get https://github.com/marijnheule/drat-trim.git  2e3b2dc0ecf938addbd779d42877b6ed69d9a985 drat-trim
get https://github.com/tanyongkiam/cake_lpr.git   033aad53d1733bd4b8ca41cf6f1b5fb5d84f8de2 cake_lpr
(cd kissat && ./configure >/dev/null && make -j2 >/dev/null)
(cd drat-trim && make >/dev/null 2>&1)
(cd cake_lpr && make >/dev/null)
ls -l kissat/build/kissat drat-trim/drat-trim drat-trim/lrat-check cake_lpr/cake_lpr
