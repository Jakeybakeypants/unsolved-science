#!/usr/bin/env bash
# Download the published graphs into ./data (or $1) and check them against data/SHA256SUMS.
# The coordinate files are not redistributed here (no licence is stated for them).
set -euo pipefail
OUT="${1:-./data}"; mkdir -p "$OUT"
TMP="$(mktemp -d)"
# 1. Parts' 509-vertex graph: Polymath16 Dropbox folder linked by J. Parts (comment of
#    2020-03-07 on the Polymath16 fifteenth thread); fallback: mirror in vasnesterov/HadwigerNelson
#    (LF line endings; converting to CRLF gives the identical bytes).
if curl -sfL -o "$TMP/parts.zip" 'https://www.dropbox.com/sh/o5jdo163zycx5sc/AAB7ll1DfO36ILTISP4G0TX9a?dl=1'; then
  python3 -I -c 'import sys,zipfile; open(sys.argv[2],"wb").write(zipfile.ZipFile(sys.argv[1]).read("v509e2442.vtx"))' \
    "$TMP/parts.zip" "$OUT/parts_v509e2442.vtx"
else
  curl -sfL -o "$TMP/m.vtx" https://raw.githubusercontent.com/vasnesterov/HadwigerNelson/ad7843546da5f4db4fcf9827e0951f34295ad7cc/vtx/509_parts.vtx
  python3 -I -c 'import sys; open(sys.argv[2],"wb").write(open(sys.argv[1],"rb").read().replace(b"\n",b"\r\n"))' "$TMP/m.vtx" "$OUT/parts_v509e2442.vtx"
fi
# 2. Heule's 510-vertex graph and its published edge list (marijnheule/CNP-SAT).
H=https://raw.githubusercontent.com/marijnheule/CNP-SAT/bb414955a6ef5f49f7df2b245b1e778aa67c068a
curl -sfL -o "$OUT/heule_510.vtx" "$H/vtx/510.vtx"
curl -sfL -o "$OUT/heule_510.edge" "$H/edge/510.edge"
# 3. Heule & Przybocki's 449-vertex graph (bprzybocki/G449, arXiv:2611.28518).
G=https://raw.githubusercontent.com/bprzybocki/G449/125bfda97ed1d336f84694de04dedcfb349c5164
curl -sfL -o "$OUT/G449.k21" "$G/G449.k21"
curl -sfL -o "$OUT/G449.s6" "$G/G449.s6"
rm -rf "$TMP"
cp "$(dirname "$0")/data/SHA256SUMS" "$OUT/SHA256SUMS" 2>/dev/null || true
(cd "$OUT" && sha256sum -c SHA256SUMS)
