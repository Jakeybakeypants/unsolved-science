"""SOC-20325 synthetic process-screen regression, not research participants or data."""
import argparse
import json
import urllib.request

DOI = "10.1007/s11747-024-01022-z"


def snapshot(trace):
    return trace["consulted"], trace["final_time"], trace["pilot_attended"]


def influence_trace_screen(trace):
    draft, feedback, revision, commit = (trace[k] for k in ("draft", "feedback", "revision", "commit"))
    draft_time, old_time = draft
    feedback_time, evidence_id, local_requested_time = feedback
    revision_time, new_time, source_id = revision
    commit_time, committed_time = commit
    return (
        draft_time < feedback_time < revision_time < commit_time
        and source_id == evidence_id
        and old_time != new_time
        and new_time == local_requested_time == committed_time == trace["final_time"]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        req = urllib.request.Request(
            f"https://api.crossref.org/works/{DOI}",
            headers={"User-Agent": "UnsolvedScience-SOC-20325-source-check/1.0"},
        )
        with urllib.request.urlopen(req, timeout=25) as response:
            m = json.load(response)["message"]
        assert m["DOI"].casefold() == DOI and "marketplace literacy" in m["title"][0].casefold()
        print("Crossref verified:", m["title"][0])

    same_outcome = {"consulted": 8, "final_time": "17:00", "pilot_attended": 7}
    responsive = dict(
        same_outcome, draft=(0, "10:00"), feedback=(1, "E1", "17:00"),
        revision=(2, "17:00", "E1"), commit=(3, "17:00"),
    )
    retrofitted = dict(
        same_outcome, draft=(0, "10:00"), revision=(1, "17:00", "E1"),
        commit=(2, "17:00"), feedback=(3, "E1", "17:00"),
    )
    assert snapshot(responsive) == snapshot(retrofitted) == (8, "17:00", 7)
    assert influence_trace_screen(responsive) and not influence_trace_screen(retrofitted)
    print("Identical snapshot:", snapshot(responsive))
    print("Process screen:", influence_trace_screen(responsive), influence_trace_screen(retrofitted))
    print("[PASS] exact decision-timing acceptance counterexample")


if __name__ == "__main__":
    main()
