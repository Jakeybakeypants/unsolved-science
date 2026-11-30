#!/usr/bin/env python3
"""List every catalog entry whose source is a Zenodo record (DOI prefix 10.5281/zenodo or a
zenodo.org URL) and attach its DataCite metadata (https://api.datacite.org/dois/<doi>).

usage: python3 list_zenodo_entries.py CATALOG.json [CATALOG.json ...] [--cache DIR] [--out FILE]
Catalog files are the site's domain JSON exports (physical-sciences.json, formal-sciences.json).
DataCite answers are cached in --cache (default ./datacite_cache) so a re-run is offline.
The claim_class field (resolution_or_derivation_claim, open_problems_or_survey_title_no_resolution_keyword, other) is a keyword heuristic on the record's own title and abstract
(documented below); it is a triage aid, not a judgement of the work.
Standard library only. Runtime: about 3 minutes uncached (0.4 s between requests), < 2 s cached.
"""
import argparse, collections, html, json, os, re, sys, time, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("catalogs", nargs="+")
ap.add_argument("--cache", default="datacite_cache")
ap.add_argument("--out", default="zenodo_entries.json")
a = ap.parse_args()
os.makedirs(a.cache, exist_ok=True)

RESOLVE = re.compile(r"\b(resol\w*|solv\w*|solutions?|proofs?|end of open problems|prove[sn]?|derivation|derive[sd]?|theory of everything|settle[sd]?|closing|closes|answer\w*|complete (?:derivation|framework|theory))\b", re.I)
SURVEY = re.compile(r"\b(review|survey|unsolved problems|open (?:problems?|questions?|challenges)|challenges|perspectives?|roadmap|benchmark|dataset)\b", re.I)

def classify(title, desc):
    t = title + " " + desc[:1500]
    if RESOLVE.search(title) or re.search(r"\b(we (?:resolve|solve|prove|derive)|resolves|solves|is resolved|are resolved|formally resolved|proof of)\b", desc[:1500], re.I):
        return "resolution_or_derivation_claim"
    if SURVEY.search(title):
        return "open_problems_or_survey_title_no_resolution_keyword"
    return "other"

rows = []
for path in a.catalogs:
    for e in json.load(open(path)):
        for s in e.get("sources", []):
            u = s.get("url", "")
            m = re.search(r"(10\.5281/zenodo\.\d+)", u, re.I) or re.search(r"zenodo\.org/records?/(\d+)", u, re.I)
            if not m:
                continue
            doi = m.group(1).lower() if m.group(1).startswith("10.") else "10.5281/zenodo." + m.group(1)
            rows.append((os.path.basename(path), e, u, doi))
            break

out = []
for fname, e, u, doi in rows:
    p = os.path.join(a.cache, doi.replace("/", "_") + ".json")
    if not os.path.exists(p):
        req = urllib.request.Request("https://api.datacite.org/dois/" + doi, headers={"User-Agent": "catalog-audit-script"})
        open(p, "wb").write(urllib.request.urlopen(req, timeout=30).read())
        time.sleep(0.4)
    d = json.load(open(p))["data"]["attributes"]
    desc = " ".join(x.get("description", "") or "" for x in d.get("descriptions") or [])
    desc = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(desc))).strip()
    title = (d.get("titles") or [{}])[0].get("title", "")
    rel = d.get("relatedIdentifiers") or []
    ext = [f"{x.get('relationType')}:{x.get('relatedIdentifier')}" for x in rel
           if not str(x.get("relatedIdentifier", "")).lower().startswith("10.5281/zenodo")]
    out.append(dict(
        id=e["id"], catalog=fname, title=e["title"], source_url=u, doi=doi,
        catalog_status=e.get("status"), catalog_statement=e.get("statement"), catalog_source_type=e.get("source_type"),
        verification_tier=(e.get("verification") or {}).get("tier"), impact_rank=e.get("impact_rank"),
        datacite=dict(
            title=title, creators=[c.get("name") for c in d.get("creators") or []], publisher=d.get("publisher"),
            published=d.get("published") or d.get("publicationYear"), registered=(d.get("registered") or "")[:10],
            resource_type_general=(d.get("types") or {}).get("resourceTypeGeneral"),
            resource_type=(d.get("types") or {}).get("resourceType") or None,
            version=d.get("version"), version_count=d.get("versionCount"), citation_count=d.get("citationCount"),
            rights=[x.get("rightsIdentifier") for x in d.get("rightsList") or []],
            non_zenodo_related_identifiers=ext, abstract_excerpt=desc[:400]),
        claim_class=classify(title, desc)))

cnt = collections.Counter
summary = dict(
    n_entries=len(out), by_catalog=dict(cnt(o["catalog"] for o in out)),
    by_claim_class=dict(cnt(o["claim_class"] for o in out)),
    by_catalog_and_claim_class={f"{k[0]}|{k[1]}": v for k, v in sorted(cnt((o["catalog"], o["claim_class"]) for o in out).items())},
    datacite_publisher=dict(cnt(o["datacite"]["publisher"] for o in out)),
    datacite_resource_type_general=dict(cnt(o["datacite"]["resource_type_general"] for o in out)),
    datacite_citation_count_zero=sum(1 for o in out if not o["datacite"]["citation_count"]),
    catalog_statement_says_peer_reviewed=sum(1 for o in out if "Peer-reviewed" in (o["catalog_statement"] or "")),
    catalog_source_type=dict(cnt(o["catalog_source_type"] for o in out)),
    catalog_status=dict(cnt(o["catalog_status"] for o in out)),
    verification_tier=dict(cnt(o["verification_tier"] for o in out)),
    entries_whose_first_creator_has_10_or_more=[n for n, k in cnt(o["datacite"]["creators"][0] if o["datacite"]["creators"] else "" for o in out).items() if k >= 10],
)
json.dump(dict(generated_by="list_zenodo_entries.py", datacite_api="https://api.datacite.org/dois/<doi>",
               selection="sources[].url contains 10.5281/zenodo or zenodo.org", summary=summary, entries=out),
          open(a.out, "w"), indent=1, ensure_ascii=False)
print(json.dumps(summary, indent=1, ensure_ascii=False))
