"""pocheon_raw.json 에서 어룡동 거래만 뽑아 pocheon_tpl.html -> pocheon.html"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, "pocheon_raw.json"), encoding="utf-8"))
rows = [[r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], 1 if r[10] else 0]
        for r in d["rows"] if r[0].endswith("어룡동")]
from collections import defaultdict
PY = 3.305785
cut = int(d["updated"][:4]) - 3
g = defaultdict(list)
for r in d["rows"]:
    if r[2] == "답" and r[3] == "계획관리지역" and not r[10] and r[6] >= cut:
        g[r[0]].append(r[5] / (r[4] / PY))
def q(a, p):
    a = sorted(a); i = (len(a) - 1) * p; l = int(i)
    return a[l] + (a[min(l + 1, len(a) - 1)] - a[l]) * (i - l)
dong = sorted([[k, len(v), round(q(v, .5)), round(q(v, .25)), round(q(v, .75))] for k, v in g.items() if len(v) >= 5], key=lambda x: x[2])
data = json.dumps(dict(updated=d["updated"], rows=rows, dong=dong), ensure_ascii=False, separators=(",", ":"))
t = open(os.path.join(H, "pocheon_tpl.html"), encoding="utf-8").read().replace("/*DATA*/null", data)
open(os.path.join(H, "pocheon.html"), "w", encoding="utf-8").write(t)
print("pocheon.html", len(rows), "rows")
