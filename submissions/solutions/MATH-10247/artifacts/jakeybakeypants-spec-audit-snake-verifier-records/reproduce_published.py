#!/usr/bin/env python3
"""Rebuild the verified table and re-verify every published record sequence (MATH-10247).

    python3 reproduce_published.py                 # offline: re-verify the committed sequences
    python3 reproduce_published.py --fetch DIR     # re-download the sources into DIR, rebuild
                                                   # records_table.json + published_sequences.json
    python3 reproduce_published.py --source-dir DIR [--census-dir DIR2]
    python3 reproduce_published.py --recheck-dir DIR3   # a later download: are the table sources unchanged?

Sources (all fetched 2026-11-30, SHA-256 of the bytes received is recorded):
  * OEIS A099155 / A000937 (proven maxima, d <= 8)
  * https://www.minortriad.com/snake/ (the live table of best known lengths, d <= 13, with one
    transition sequence per entry embedded in the page)
  * https://github.com/williamtoner/SnakeBox (MIT): q13_2946.txt, q13_2944.txt, q14_5850.txt
  * optional: the Caltech census data (github.com/Math-AI-Caltech/Snake-in-the-Box); it has no
    licence file, so it is verified in place and only counts and file hashes are recorded.

Writes reproduction_results.json.  Standard library only; about 15 s offline.
"""
import argparse
import csv
import datetime
import hashlib
import html
import json
import pathlib
import re
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify_snake as vs  # noqa: E402

URLS = {
    "A099155.txt": "https://oeis.org/search?q=id:A099155&fmt=text",
    "A000937.txt": "https://oeis.org/search?q=id:A000937&fmt=text",
    "wiki.txt": "https://en.wikipedia.org/w/index.php?title=Snake-in-the-box&action=raw",
    "minortriad.html": "https://www.minortriad.com/snake/",
    "q13_2946.txt": "https://raw.githubusercontent.com/williamtoner/SnakeBox/main/q13_2946.txt",
    "q13_2944.txt": "https://raw.githubusercontent.com/williamtoner/SnakeBox/main/q13_2944.txt",
    "q14_5850.txt": "https://raw.githubusercontent.com/williamtoner/SnakeBox/main/q14_5850.txt",
}
CENSUS_URL = "https://raw.githubusercontent.com/Math-AI-Caltech/Snake-in-the-Box/main/"


def sha_file(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def fetch_all(dest):
    dest.mkdir(parents=True, exist_ok=True)
    for name, url in URLS.items():
        subprocess.run(["curl", "-sS", "-L", "-m", "90", "-o", str(dest / name), url], check=True)
        time.sleep(2)


def oeis_terms(path, anum):
    for line in pathlib.Path(path).read_text().splitlines():
        if line.startswith(f"%S {anum} "):
            terms = [int(x) for x in line.split(None, 2)[2].strip().rstrip(",").split(",")]
        if line.startswith(f"%O {anum} "):
            offset = int(line.split(None, 2)[2].split(",")[0])
    return offset, terms


def parse_minortriad(path):
    text = pathlib.Path(path).read_text(errors="replace")
    body = text[text.index("function all_snakes"):text.index("function all_citations")]
    seqs = re.findall(r'\{\s*id:"(\w+)",\s*ref:"(\w+)"\s*,\s*ts:\s*"((?:[^"\\]|\\.)*)"\s*\}', body, flags=re.S)
    cites = dict(re.findall(r'\{ key:"(\w+)", val:"((?:[^"\\]|\\.)*)" \}', text))
    listed = {m.group(1): int(m.group(2)) for m in re.finditer(r"load_snake\('(\w+)'\)\">(\d+)</a>", text)}
    out = []
    for sid, ref, ts in seqs:
        cite = html.unescape(re.sub(r"<[^>]+>", " ", cites.get(ref, ref).replace('\\"', '"')))
        out.append({
            "id": sid,
            "d": int(sid[2:]),
            "kind": {"sn": "snake", "co": "coil", "sc": "symmetric coil"}[sid[:2]],
            "listed_length": listed.get(sid),
            "ref_key": ref,
            "citation": re.sub(r"\s+", " ", cite).strip(),
            "alphabet": "hex",
            "transitions": re.sub(r"[^0-9a-f]", "", ts.lower()),
        })
    return out


def wiki_numbers(path):
    text = pathlib.Path(path).read_text()
    rows = re.findall(r"^:([\d, ]+)", text, flags=re.M)
    return [[int(x) for x in r.replace(" ", "").rstrip(".").split(",") if x] for r in rows]


def build(source_dir, fetched_utc):
    off_s, a099155 = oeis_terms(source_dir / "A099155.txt", "A099155")
    off_c, a000937 = oeis_terms(source_dir / "A000937.txt", "A000937")
    exact_snake = {d: v for d, v in zip(range(off_s, off_s + len(a099155)), a099155)}
    exact_coil = {d: v for d, v in zip(range(off_c, off_c + len(a000937)), a000937)}
    seqs = parse_minortriad(source_dir / "minortriad.html")
    by_id = {s["id"]: s for s in seqs}
    rows = {}
    for d in range(1, 14):
        sn = by_id.get(f"sn{d}", {}).get("listed_length")
        co = by_id.get(f"co{d}", {}).get("listed_length")
        sc = by_id.get(f"sc{d}", {}).get("listed_length")
        row = {
            "snake": exact_snake.get(d, sn), "snake_exact": d in exact_snake,
            "coil": exact_coil.get(d, co) if d >= 2 else None, "coil_exact": d in exact_coil and d >= 2,
            "symmetric_coil": sc,
            "minortriad_listed": {"snake": sn, "coil": co, "symmetric_coil": sc},
        }
        if d in exact_snake and sn is not None and sn != exact_snake[d]:
            raise SystemExit(f"OEIS and minortriad disagree on the d={d} snake")
        if d in exact_coil and co is not None and co != exact_coil[d]:
            raise SystemExit(f"OEIS and minortriad disagree on the d={d} coil")
        rows[str(d)] = row
    table = {
        "problem_id": "MATH-10247",
        "fetched_utc": fetched_utc,
        "conventions": "snake length = number of edges of the induced path (OEIS A099155); coil length = number of vertices = edges of the induced cycle (OEIS A000937). 'exact' = proven maximum; otherwise the entry is the best published lower bound, not a maximum.",
        "sources": {
            name: {"url": URLS[name], "sha256": sha_file(source_dir / name)}
            for name in ("A099155.txt", "A000937.txt", "minortriad.html", "wiki.txt")
        },
        "oeis": {"A099155": {"offset": off_s, "terms": a099155}, "A000937": {"offset": off_c, "terms": a000937}},
        "wikipedia_rows_as_fetched": wiki_numbers(source_dir / "wiki.txt"),
        "wikipedia_note": "The Wikipedia page (cited to minortriad.com, access-date 2026-07-23) is stale for d = 11..13; the live minortriad table is used.",
        "rows": rows,
    }
    for s in seqs:
        s["source_url"] = URLS["minortriad.html"]
        s["source_sha256"] = table["sources"]["minortriad.html"]["sha256"]
    for name, d in (("q13_2946.txt", 13), ("q13_2944.txt", 13), ("q14_5850.txt", 14)):
        txt = (source_dir / name).read_text().strip()
        seqs.append({
            "id": "toner_" + name[:-4], "d": d, "kind": "snake", "listed_length": int(name[4:-4]),
            "ref_key": "Toner2026a", "citation": "William Toner, https://github.com/williamtoner/SnakeBox/ (2026), MIT licence, (c) 2026 William Toner.",
            "alphabet": "base36", "transitions": txt, "source_url": URLS[name], "source_sha256": sha_file(source_dir / name),
        })
    return table, {"note": "Record sequences copied verbatim (white space removed) from the sources named per entry; they are the cited authors' results, not ours.", "sequences": seqs}


def verify_all(table, published):
    results = []
    ok = True
    for s in published["sequences"]:
        trans = vs.parse_transitions(s["transitions"], s["alphabet"])
        verts = vs.vertices_from_transitions(trans)
        kind = "snake" if s["kind"] == "snake" else "coil"
        rep = vs.verify(s["d"], kind, verts)
        brute = vs.verify_bruteforce(s["d"], kind, verts)
        entry = {
            "id": s["id"], "d": s["d"], "kind": s["kind"], "ref_key": s["ref_key"],
            "listed_length": s["listed_length"], "verified_length": rep["length"],
            "valid": rep["valid"], "bruteforce_agrees": brute == rep["valid"],
            "coordinates_used": rep["coordinates_used"],
            "sha256_transitions": hashlib.sha256(s["transitions"].encode()).hexdigest(),
            "sha256_vertices_space_separated": vs.sha256_text(" ".join(map(str, verts if kind == "snake" else verts[:-1]))),
        }
        if s["kind"] == "symmetric coil":
            h = len(trans) // 2
            entry["second_half_repeats_first"] = len(trans) % 2 == 0 and trans[:h] == trans[h:]
        if rep["valid"]:
            entry["table_status"] = vs.compare_to_table(s["d"], kind, rep["length"], table)["status"]
        good = rep["valid"] and entry["bruteforce_agrees"] and rep["length"] == s["listed_length"] \
            and entry.get("second_half_repeats_first", True)
        entry["reproduced"] = good
        ok = ok and good
        results.append(entry)
    return ok, results


def verify_census(cdir, table, full):
    """Verify the Caltech census files in place (they are not redistributed here)."""
    csv.field_size_limit(10 ** 9)
    out = {"repository": "https://github.com/Math-AI-Caltech/Snake-in-the-Box", "files": []}
    plan = [("record_coils.csv", "coil", 1), ("record_symmetric_coils.csv", "coil", 1),
            ("beam_anchor_dim9_190.csv", "snake", 1), ("unz/snakes_dim9_190.csv", "snake", 1),
            ("unz/record_snakes.csv", "snake", 1)]
    ok = True
    for rel, kind, _ in plan:
        p = cdir / rel
        if not p.exists():
            continue
        counts, bad, skipped = {}, 0, 0
        n12 = 0
        with open(p, newline="") as fh:
            for row in csv.DictReader(fh):
                n, length = int(row["n"]), int(row["length"])
                if rel.endswith("record_snakes.csv") and n == 12 and not full:
                    n12 += 1
                    if n12 % 50 != 1:       # deterministic sample: rows 1, 51, 101, ... of the n=12 block
                        skipped += 1
                        continue
                trans = [int(x) for x in row["actions"].split()]
                verts = [int(x) for x in row["vertices"].split()]
                from_actions = vs.vertices_from_transitions(trans)
                if kind == "coil":
                    same = from_actions[:-1] == verts and from_actions[-1] == verts[0]
                else:
                    same = from_actions == verts
                rep = vs.verify(n, kind, verts)
                if not (same and rep["valid"] and rep["length"] == length):
                    bad += 1
                key = f"d={n} length={length}"
                counts[key] = counts.get(key, 0) + 1
        ok = ok and bad == 0
        src = "record_snakes.csv.zip" if rel.startswith("unz/") else rel
        out["files"].append({"file": rel, "kind": kind, "verified_rows": counts, "invalid_rows": bad,
                             "rows_skipped_by_sampling": skipped,
                             "download": CENSUS_URL + src, "download_sha256": sha_file(cdir / src)})
    out["all_verified_rows_valid"] = ok
    return ok, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", metavar="DIR")
    ap.add_argument("--source-dir", metavar="DIR")
    ap.add_argument("--census-dir", metavar="DIR")
    ap.add_argument("--census-full", action="store_true", help="verify all 34,688 d=12 census rows instead of every 50th")
    ap.add_argument("--fetched-utc", help="timestamp to record for sources already on disk")
    ap.add_argument("--recheck-dir", metavar="DIR", help="a later download of the same sources: record whether the table sources are unchanged")
    ap.add_argument("--rechecked-utc")
    ap.add_argument("--cross-check", metavar="PATH", help="another snake verifier exposing verify({'n':..,'vertices':..}) -> (ok, report), "
                    "e.g. ../verify_snake.py from the audit merged as PR #344: run it on every snake sequence and on the negative cases")
    ap.add_argument("--exact-bin", metavar="PATH", help="compiled snake_search: re-derive the maxima for d <= 6 by exhaustive search")
    a = ap.parse_args()
    t0 = time.time()
    src = None
    if a.fetch:
        src = pathlib.Path(a.fetch)
        fetch_all(src)
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    elif a.source_dir:
        src = pathlib.Path(a.source_dir)
        stamp = a.fetched_utc or "unknown"
    if src:
        table, published = build(src, stamp)
        (HERE / "records_table.json").write_text(json.dumps(table, indent=1) + "\n")
        (HERE / "published_sequences.json").write_text(json.dumps(published, indent=1) + "\n")
    table = json.loads((HERE / "records_table.json").read_text())
    if a.recheck_dir:
        rd = pathlib.Path(a.recheck_dir)
        same = {name: sha_file(rd / name) == info["sha256"] for name, info in table["sources"].items()}
        table["recheck"] = {"utc": a.rechecked_utc or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                            "sources_byte_identical": same, "all_identical": all(same.values())}
        (HERE / "records_table.json").write_text(json.dumps(table, indent=1) + "\n")
        print("recheck:", table["recheck"])
    published = json.loads((HERE / "published_sequences.json").read_text())
    ok, results = verify_all(table, published)
    res_path = HERE / "reproduction_results.json"
    prev = json.loads(res_path.read_text()) if res_path.exists() else {}
    out = {
        "problem_id": "MATH-10247",
        "table_fetched_utc": table["fetched_utc"],
        "table_rechecked": table.get("recheck"),
        "sequences_checked": len(results),
        "all_reproduced": ok,
        "results": results,
        "census": prev.get("census"),
        "exhaustive_small_d": prev.get("exhaustive_small_d"),
        "cross_check": prev.get("cross_check"),
    }
    if a.cross_check:
        import importlib.util
        spec = importlib.util.spec_from_file_location("other_snake_verifier", a.cross_check)
        other = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(other)
        rows, agree = [], True
        for s in published["sequences"]:
            verts = vs.vertices_from_transitions(vs.parse_transitions(s["transitions"], s["alphabet"]))
            for kind_as_snake, vlist in (("as listed", verts), ("first vertex dropped", verts[1:])):
                if s["kind"] != "snake" and kind_as_snake == "first vertex dropped":
                    vlist = verts[:-2]          # an induced cycle minus one vertex is an induced path
                if s["d"] > getattr(other, "MAX_N", 99) or not vlist:
                    continue
                mine = vs.verify(s["d"], "snake", vlist)
                theirs_ok, theirs = other.verify({"n": s["d"], "vertices": vlist})
                same = mine["valid"] == theirs_ok and (not theirs_ok or theirs.get("length") == mine["length"])
                agree = agree and same
                rows.append({"id": s["id"], "case": kind_as_snake, "ours_valid": mine["valid"], "ours_length": mine["length"],
                             "other_valid": theirs_ok, "other_status": theirs.get("record_status"), "agree": same})
        negatives = [(2, [0, 1, 3, 2]), (3, [0, 1, 3, 7, 5]), (3, [0, 1, 0]), (3, [0, 3]), (3, [0, 8])]
        for d, vlist in negatives:
            same = vs.verify(d, "snake", vlist)["valid"] == other.verify({"n": d, "vertices": vlist})[0] is False
            agree = agree and same
            rows.append({"id": f"negative d={d} {vlist}", "agree": same})
        out["cross_check"] = {"other_verifier": "submissions/solutions/MATH-10247/artifacts/verify_snake.py (merged upstream as PR #344, borisalmonacid)",
                              "other_sha256": sha_file(a.cross_check), "cases": len(rows), "all_agree": agree,
                              "coils_read_as_snakes_rejected_by_both": all(not r["ours_valid"] and not r["other_valid"] for r in rows
                                                                            if r.get("case") == "as listed" and r["id"][:2] in ("co", "sc")),
                              "rows": rows}
        ok = ok and agree
    if a.exact_bin:
        ex = {"method": "snake_search exact D: complete depth-first search from vertex 0 with coordinates introduced in increasing order (every snake is equivalent to such a one under translations and coordinate permutations)", "rows": []}
        for d in range(1, 7):
            line = subprocess.run([a.exact_bin, "exact", str(d)], capture_output=True, text=True, check=True).stdout.strip()
            m = re.search(r"max_snake_length=(\d+) nodes=(\d+)", line)
            row = {"d": d, "max_snake_length": int(m.group(1)), "search_nodes": int(m.group(2)),
                   "oeis_A099155": table["rows"][str(d)]["snake"]}
            row["agrees"] = row["max_snake_length"] == row["oeis_A099155"]
            ok = ok and row["agrees"]
            ex["rows"].append(row)
        out["exhaustive_small_d"] = ex
    if a.census_dir:
        cok, census = verify_census(pathlib.Path(a.census_dir), table, a.census_full)
        out["census"] = census
        ok = ok and cok
    res_path.write_text(json.dumps(out, indent=1) + "\n")
    for r in results:
        print(f"{r['id']:16s} d={r['d']:2d} {r['kind']:15s} listed {r['listed_length']:5d} verified {r['verified_length']!s:>5} "
              f"{'ok' if r['reproduced'] else 'FAIL'}  {r.get('table_status', '')}")
    print(f"{sum(r['reproduced'] for r in results)}/{len(results)} published sequences reproduced; "
          f"runtime {time.time() - t0:.1f} s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
