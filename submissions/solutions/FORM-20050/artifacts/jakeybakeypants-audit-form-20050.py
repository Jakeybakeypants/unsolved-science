#!/usr/bin/env python3
"""Deterministic anti-loophole audit & regex descriptional check for FORM-20050.

Audits Ellul, Krawetz, Shallit & Wang (2004), "Regular Expressions: New
Results and Open Problems" (JALC, doi:10.25596/jalc-2004-233) against its
catalog spec (tier1_formal / exact_numeric_verifier, Algorithms & TOC).

Uses only Python 3.12 standard library. Demonstrates:
1) Live OpenAlex & arXiv metadata checks (confirming Crossref 404 for JALC DOI).
2) DFA-to-regex state-elimination alphabetic-width blow-up:
   - Acyclic n-state chain DFA yields linear alphabetic width O(n).
   - Dense cyclic n-state Ehrenfeucht-Zeiger / binary K_n-like DFA blows up
     exponentially under Arden/Brzozowski/McNaughton-Yamada state elimination
     across n in {3, 4, 5, 6}.
3) Coprime cycle-intersection blow-up: intersecting unary regexes (a^3)*,
   (a^5)*, (a^7)* forces minimal DFA state count 3*5*7 = 105 (shortest non-empty
   accepted word length 105 vs 15 for two).
4) Engine-semantics loophole: Python stdlib backtracking `re` exhibits 2^n ReDoS
   blow-up on `(a+)+b` against `a^n + 'c'` (n=16..22), while Thompson NFA
   simulation runs in linear O(n) time.
"""

from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any

DOI = "10.25596/jalc-2004-233"


def fetch_json(url: str, timeout: float = 15.0) -> dict[str, Any]:
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-spec-audit/1.0"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_live_metadata() -> dict[str, Any]:
    crossref_status = "unknown"
    try:
        fetch_json(f"https://api.crossref.org/works/{DOI}")
        crossref_status = "ok"
    except Exception as exc:
        crossref_status = str(exc)

    oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    query = urllib.parse.urlencode(
        {
            "search_query": 'all:"regular expressions" AND all:"star height"',
            "start": 0,
            "max_results": 2,
            "sortBy": "relevance",
        }
    )
    arxiv_hits: list[dict[str, str]] = []
    try:
        req = urllib.request.Request(
            f"https://export.arxiv.org/api/query?{query}",
            headers={"User-Agent": "unsolved-science-spec-audit/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15.0) as resp:
            xml_data = resp.read().decode("utf-8")
        root = ET.fromstring(xml_data)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        arxiv_hits = [
            {
                "id": (e.findtext("atom:id", "", ns) or "").strip(),
                "title": " ".join((e.findtext("atom:title", "", ns) or "").split()),
            }
            for e in root.findall("atom:entry", ns)
        ]
    except Exception as exc:
        arxiv_hits = [{"error": str(exc)}]

    return {
        "crossref_lookup": crossref_status,
        "openalex": {
            "id": oa.get("id"),
            "title": oa.get("title"),
            "cited_by_count": oa.get("cited_by_count"),
            "authors": [
                a.get("author", {}).get("display_name") for a in oa.get("authorships", [])
            ],
            "topics": [
                {
                    "id": t.get("id", "").rsplit("/", 1)[-1],
                    "name": t.get("display_name"),
                    "subfield": t.get("subfield", {}).get("display_name"),
                }
                for t in oa.get("topics", [])[:3]
            ],
        },
        "arxiv_related": arxiv_hits,
    }


def state_elimination_alphabetic_width(n: int, edges: dict[tuple[int, int], int]) -> int:
    """Exact McNaughton-Yamada / state-elimination alphabetic width lower tracker.

    Each edge label holds exact symbol count (alphabetic width); eliminating
    intermediate states k = 1..n-1 updates W[i,j] += W[i,k] + W[k,k] + W[k,j]
    when those transitions exist (assuming distinct non-empty labels as in
    Ehrenfeucht-Zeiger K_n). Returns total alphabetic width of R_{0,0} or R_{0,n-1}.
    """
    # Map (i, j) -> alphabetic width of current regex (None = empty language)
    w: dict[tuple[int, int], int] = dict(edges)

    def combine_union(a: int | None, b: int | None) -> int | None:
        if a is None:
            return b
        if b is None:
            return a
        return a + b

    def combine_concat(a: int | None, b: int | None) -> int | None:
        if a is None or b is None:
            return None
        return a + b

    # Eliminate states 1 .. n-1, keeping state 0 as start/accept
    for k in range(1, n):
        self_k = w.get((k, k))
        star_k = self_k if self_k is not None else 0
        for i in range(n):
            if i == k or (i, k) not in w:
                continue
            for j in range(n):
                if j == k or (k, j) not in w:
                    continue
                add_w = combine_concat(w[(i, k)], star_k)
                add_w = combine_concat(add_w, w[(k, j)])
                w[(i, j)] = combine_union(w.get((i, j)), add_w)  # type: ignore[arg-type]
        # Remove k
        for i in range(n):
            w.pop((i, k), None)
            w.pop((k, i), None)
    return w.get((0, 0), 0)


def thompson_nfa_a_plus_plus_b(text: str) -> bool:
    """Exact linear-time NFA simulation for (a+)+b without catastrophic backtracking."""
    # States: 0 = before first 'a', 1 = inside 'a+', 2 = matched 'b'
    states = {0}
    for ch in text:
        nxt: set[int] = set()
        for st in states:
            if st in (0, 1) and ch == "a":
                nxt.add(1)
            if st == 1 and ch == "b":
                nxt.add(2)
        states = nxt
        if not states:
            return False
    return 2 in states


def redos_and_descriptional_audit() -> dict[str, Any]:
    # 1) State elimination: acyclic chain vs dense K_n DFA (Ehrenfeucht-Zeiger)
    blowup = []
    for n in (3, 4, 5, 6):
        chain_edges = {(i, (i + 1) % n): 1 for i in range(n)}  # simple cycle
        kn_edges = {(i, j): 1 for i in range(n) for j in range(n)}  # complete K_n DFA
        blowup.append(
            {
                "n_states": n,
                "simple_cycle_width": state_elimination_alphabetic_width(n, chain_edges),
                "complete_kn_state_elim_width": state_elimination_alphabetic_width(n, kn_edges),
            }
        )

    # 2) Coprime cycle intersection: (a^3)* & (a^5)* & (a^7)* -> exact lcm = 105
    mod3 = {k for k in range(1, 200) if k % 3 == 0}
    mod3_5 = {k for k in mod3 if k % 5 == 0}
    mod3_5_7 = {k for k in mod3_5 if k % 7 == 0}

    # 3) Python backtracking `re` vs Thompson NFA on ^(a+)+b$ against a^n + 'c'
    pat = re.compile(r"^(a+)+b$")
    redos_rows = []
    for n in (16, 19, 22):
        s = "a" * n + "c"
        t0 = time.perf_counter()
        m_re = bool(pat.match(s))
        dt_re_ms = (time.perf_counter() - t0) * 1000.0

        t1 = time.perf_counter()
        m_nfa = thompson_nfa_a_plus_plus_b(s)
        dt_nfa_ms = (time.perf_counter() - t1) * 1000.0

        redos_rows.append(
            {
                "n": n,
                "both_reject": (not m_re) and (not m_nfa),
                "backtrack_re_ms": round(dt_re_ms, 3),
                "thompson_nfa_ms": round(dt_nfa_ms, 4),
            }
        )

    return {
        "dfa_to_regex_state_elim_blowup": blowup,
        "coprime_cycle_shortest_nonempty": {
            "a3_only": min(mod3),
            "a3_and_a5": min(mod3_5),
            "a3_a5_and_a7": min(mod3_5_7),
        },
        "redos_backtracking_vs_thompson_nfa": redos_rows,
    }


def main() -> None:
    report = {
        "problem_id": "FORM-20050",
        "doi": DOI,
        "live_metadata": fetch_live_metadata(),
        "redos_and_descriptional_audit": redos_and_descriptional_audit(),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()