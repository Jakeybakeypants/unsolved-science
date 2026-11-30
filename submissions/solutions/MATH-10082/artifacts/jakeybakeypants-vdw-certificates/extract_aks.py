#!/usr/bin/env python3
"""Extract the run-length-encoded certificates for w(2;3,t), 20 <= t <= 39, from the
TeX source of Ahmed, Kullmann, Snevily, arXiv:1102.5433v4 (Appendix A.1, A.2) and write
them as verifier certificates.  In the paper 0 = colour with no 3-term AP, 1 = colour
with no t-term AP, so k = [3, t].
Usage: extract_aks.py main.tex outdir
"""
import json, re, sys, os
tex = open(sys.argv[1], encoding="utf8", errors="replace").read()
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
start = tex.index(r"\subsection{Conjectured precise lower bounds for $\vdw(2;3,t)$}")
end = tex.index(r"\subsection{Good palindromic partitions}")
body = tex[start:end]
parts = re.split(r"\\paragraph\{\$\\vdw\(2; 3, (\d+)\)\s*(\\geq|>)\s*(\d+)\$\}", body)
res = {}
for i in range(1, len(parts), 4):
    t, rel, val, text = int(parts[i]), parts[i+1], int(parts[i+2]), parts[i+3]
    n = val - 1 if rel == "\\geq" else val
    # keep only math content
    math = "".join(re.findall(r"\$\$(.*?)\$\$", text, re.S)) + "".join(re.findall(r"\\begin\{gather\*\}(.*?)\\end\{gather\*\}", text, re.S))
    math = math.replace("\\\\", "").replace(" ", "").replace("\n", "")
    s = []
    pos = 0
    for m in re.finditer(r"([01])(?:\^\{(\d+)\})?", math):
        assert m.start() == pos, (t, math[pos:pos+30])
        pos = m.end()
        s.append(m.group(1) * int(m.group(2) or 1))
    assert pos == len(math), (t, math[pos:pos+30])
    s = "".join(s)
    res[t] = (n, s)
    print(t, rel, val, "n =", n, "len =", len(s), "zeros =", s.count("0"))
    json.dump({"r": 2, "k": [3, t], "n": len(s), "colouring": s,
               "source": "Ahmed, Kullmann, Snevily, arXiv:1102.5433v4, Appendix A (transcribed from the TeX source)",
               "claimed_in_source": "w(2;3,%d) %s %d" % (t, ">=" if rel == "\\geq" else ">", val)},
              open(os.path.join(out, "aks_w2_3_%d_n%d.json" % (t, len(s))), "w"))
