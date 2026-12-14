"""가능동·녹양동 전용 대시보드 생성: raw.json(+좌표) -> data_gn.js, index.html -> gn.html
좌표 보정은 coords_gn.json ({seq: [lat, lng]}) 이 있으면 우선 적용합니다."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
DONGS = ("가능동", "녹양동")
d = json.load(open(os.path.join(H, "raw.json"), encoding="utf-8"))
geo = json.load(open(os.path.join(H, "geo_cache.json"), encoding="utf-8"))
fix_p = os.path.join(H, "coords_gn.json")
fix = json.load(open(fix_p, encoding="utf-8")) if os.path.exists(fix_p) else {}

apts = [a for a in d["apts"] if a["dong"] in DONGS]
seqs = {a["seq"] for a in apts}
cx = (37.7500, 127.0400)
for a in apts:
    if a["seq"] in fix:
        a["lat"], a["lng"] = fix[a["seq"]]; a["acc"] = 3
    elif a["seq"] in geo and geo[a["seq"]][2] >= 2 and abs(geo[a["seq"]][0] - cx[0]) < 0.03 and abs(geo[a["seq"]][1] - cx[1]) < 0.035:
        a["lat"], a["lng"], a["acc"] = geo[a["seq"]][0], geo[a["seq"]][1], 2
    else:  # 신뢰하기 어려운 좌표 -> 동 중심(대략)
        c = (37.7480, 127.0420) if a["dong"] == "가능동" else (37.7590, 127.0370)
        a["lat"], a["lng"], a["acc"] = c[0], c[1], 0
out = dict(updated=d["updated"], apts=apts,
           trades=[t for t in d["trades"] if t[0] in seqs], rents=[r for r in d["rents"] if r[0] in seqs])
open(os.path.join(H, "data_gn.js"), "w", encoding="utf-8").write(
    "window.DATA=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";")

s = open(os.path.join(H, "index.html"), encoding="utf-8").read()
def rep(a, b, n=None):
    global s
    assert a in s, a
    s = s.replace(a, b)
rep("의정부시 아파트 실거래가 대시보드", "가능동·녹양동 아파트 실거래가 대시보드")
rep('<script src="data.js">', '<script src="data_gn.js">')
rep("의정부 매매 거래량 순위", "가능·녹양 매매 거래량 순위")
rep("의정부 전체", "가능·녹양 전체")
rep("[37.7381, 127.0337]", "[37.7500, 127.0400]")
rep(".setView([37.7500, 127.0400], 13)", ".setView([37.7500, 127.0400], 14)")
open(os.path.join(H, "gn.html"), "w", encoding="utf-8").write(s)
print("apts", len(apts), "trades", len(out["trades"]), "rents", len(out["rents"]), "fixed", len(fix))
