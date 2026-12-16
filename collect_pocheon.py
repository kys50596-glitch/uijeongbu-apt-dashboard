"""포천시 토지 실거래가 수집 -> pocheon_raw.json
사용: DATA_GO_KR_KEY=<인증키> python collect_pocheon.py
(키는 환경변수로만 받으며 파일에 저장하지 않습니다)
"""
import os, json, time, urllib.request, xml.etree.ElementTree as ET
from datetime import date

KEY = os.environ["DATA_GO_KR_KEY"]
URL = "https://apis.data.go.kr/1613000/RTMSDataSvcLandTrade/getRTMSDataSvcLandTrade"
LAWD = "41650"  # 포천시
MONTHS = 60
HERE = os.path.dirname(os.path.abspath(__file__))


def months():
    t = date.today()
    y, m = t.year, t.month
    out = []
    for _ in range(MONTHS):
        out.append(f"{y}{m:02d}")
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return out[::-1]


def fetch(ym):
    items, page = [], 1
    while True:
        q = f"{URL}?serviceKey={KEY}&LAWD_CD={LAWD}&DEAL_YMD={ym}&numOfRows=1000&pageNo={page}"
        root = None
        for _ in range(4):
            try:
                with urllib.request.urlopen(q, timeout=40) as r:
                    root = ET.fromstring(r.read())
                break
            except Exception:
                time.sleep(1.5)
        if root is None:
            print("fail", ym)
            return items
        items += [{c.tag: (c.text or "").strip() for c in it} for it in root.iter("item")]
        if page * 1000 >= int(root.findtext(".//totalCount") or 0):
            return items
        page += 1


def num(s):
    s = (s or "").replace(",", "")
    try:
        return float(s)
    except ValueError:
        return 0


rows = []
for ym in months():
    for r in fetch(ym):
        if r.get("cdealType", "").strip():  # 해제 거래 제외
            continue
        a = num(r["dealArea"])
        if a <= 0:
            continue
        rows.append([r["umdNm"], r["jibun"], r["jimok"], r["landUse"], a, int(num(r["dealAmount"])),
                     int(r["dealYear"]), int(r["dealMonth"]), int(r["dealDay"]), r.get("dealingGbn", ""),
                     r.get("shareDealingType", "")])
    print(ym, len(rows), flush=True)

with open(os.path.join(HERE, "pocheon_raw.json"), "w", encoding="utf-8") as f:
    json.dump(dict(updated=date.today().isoformat(), cols=["umd", "jibun", "jimok", "landUse", "area", "amount",
                                                          "y", "m", "d", "gbn", "share"], rows=rows),
              f, ensure_ascii=False)
print("saved", len(rows))
