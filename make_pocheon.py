"""pocheon_raw.json 에서 어룡동 거래만 뽑아 pocheon_tpl.html -> pocheon.html"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, "pocheon_raw.json"), encoding="utf-8"))
rows = [[r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], 1 if r[10] else 0]
        for r in d["rows"] if r[0].endswith("어룡동")]
data = json.dumps(dict(updated=d["updated"], rows=rows), ensure_ascii=False, separators=(",", ":"))
t = open(os.path.join(H, "pocheon_tpl.html"), encoding="utf-8").read().replace("/*DATA*/null", data)
open(os.path.join(H, "pocheon.html"), "w", encoding="utf-8").write(t)
print("pocheon.html", len(rows), "rows")
