"""의정부시 아파트 실거래가 수집 -> raw.json
사용: python collect.py   (환경변수 DATA_GO_KR_KEY 에 공공데이터포털 인증키 필요)
"""
import os, json, time, urllib.request, xml.etree.ElementTree as ET
from datetime import date

KEY = os.environ["DATA_GO_KR_KEY"]
BASE = "https://apis.data.go.kr/1613000/"
TRADE = BASE + "RTMSDataSvcAptTradeDev/getRTMSDataSvcAptTradeDev"
RENT = BASE + "RTMSDataSvcAptRent/getRTMSDataSvcAptRent"
LAWD = "41150"
MONTHS = 48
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


def fetch(url, ym):
    items, page = [], 1
    while True:
        q = f"{url}?serviceKey={KEY}&LAWD_CD={LAWD}&DEAL_YMD={ym}&numOfRows=1000&pageNo={page}"
        root = None
        for attempt in range(4):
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
        total = int(root.findtext(".//totalCount") or 0)
        if page * 1000 >= total:
            return items
        page += 1


def num(s):
    s = (s or "").replace(",", "")
    return float(s) if s else 0


def main():
    apts, trades, rents = {}, [], []
    for ym in months():
        for r in fetch(TRADE, ym):
            if r.get("cdealType", "").strip():  # 해제 거래 제외
                continue
            seq = r["aptSeq"]
            apts.setdefault(seq, dict(seq=seq, name=r["aptNm"], dong=r["umdNm"], jibun=r["jibun"],
                                      road=r.get("roadNm", ""), roadNo=r.get("roadNmBonbun", "").lstrip("0"),
                                      built=int(r["buildYear"] or 0)))
            trades.append([seq, int(r["dealYear"]), int(r["dealMonth"]), int(r["dealDay"]),
                           num(r["excluUseAr"]), int(num(r["floor"])), int(num(r["dealAmount"])), r.get("dealingGbn", "")])
        for r in fetch(RENT, ym):
            seq = r["aptSeq"]
            apts.setdefault(seq, dict(seq=seq, name=r["aptNm"], dong=r["umdNm"], jibun=r["jibun"],
                                      road=r.get("roadnm", ""), roadNo="", built=int(r["buildYear"] or 0)))
            rents.append([seq, int(r["dealYear"]), int(r["dealMonth"]), int(r["dealDay"]),
                          num(r["excluUseAr"]), int(num(r["floor"])), int(num(r["deposit"])),
                          int(num(r["monthlyRent"])), r.get("contractType", "")])
        print(ym, len(trades), len(rents), len(apts), flush=True)

    cache_path = os.path.join(HERE, "geo_cache.json")
    cache = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
    for a in apts.values():
        if a["seq"] in cache:
            a["lat"], a["lng"] = cache[a["seq"]]
    out = dict(updated=date.today().isoformat(), apts=list(apts.values()), trades=trades, rents=rents)
    with open(os.path.join(HERE, "raw.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print("saved raw.json", len(apts))


if __name__ == "__main__":
    main()
