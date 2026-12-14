"""의정부시 전역 주변시설(OSM) 한 번에 수집 -> poi.js
단지마다 실시간으로 지도 서버를 부르는 대신, 시 전체를 미리 받아 두고 화면에서는 거리만 계산합니다.
사용: python fetch_poi.py   (혼잡한 서버를 피해 재시도하므로 몇 분 걸릴 수 있음)
"""
import json, os, time, urllib.request, urllib.parse

H = os.path.dirname(os.path.abspath(__file__))
BB = "37.66,126.98,37.81,127.17"  # 남,서,북,동 (의정부시 + 여유)
MIRRORS = ["https://overpass-api.de/api/interpreter", "https://lz4.overpass-api.de/api/interpreter",
           "https://z.overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
           "https://overpass.kumi.systems/api/interpreter"]
HEAD = "[out:json][timeout:120];"
FOOD = "restaurant|cafe|fast_food|food_court|bar|pub|ice_cream|cinema|karaoke_box"
INFRA = ("school|kindergarten|childcare|university|college|hospital|clinic|doctors|dentist|pharmacy|bank|"
         "post_office|police|fire_station|townhall|library|marketplace|academy|language_school|music_school")
QUERIES = {
    "station": f'nwr[railway=station]({BB});',
    "bus": f'node[highway=bus_stop]({BB});',
    "shop_a": f'nwr[shop~"^(supermarket|convenience|department_store|mall|greengrocer|butcher|seafood|bakery|pastry|coffee|confectionery)$"]({BB});',
    "shop_b": f'nwr[shop]["shop"!~"^(supermarket|convenience|department_store|mall|greengrocer|butcher|seafood|bakery|pastry|coffee|confectionery)$"]({BB});',
    "food": f'nwr[amenity~"^({FOOD})$"]({BB});',
    "infra": f'nwr[amenity~"^({INFRA})$"]({BB});',
    "leisure": f'nwr[leisure~"^(park|playground|fitness_centre|sports_centre)$"][name]({BB});',
}
KEEP = ("name", "amenity", "shop", "railway", "highway", "leisure", "healthcare", "office", "station")


def run(q):
    for rnd in range(4):
        for m in MIRRORS:
            try:
                req = urllib.request.Request(m, data=urllib.parse.urlencode({"data": HEAD + q + "out center tags;"}).encode(),
                                             headers={"User-Agent": "uijeongbu-apt-dashboard/1.0"})
                with urllib.request.urlopen(req, timeout=150) as r:
                    return json.load(r)["elements"]
            except Exception as e:
                print("  retry", m.split("/")[2], str(e)[:40], flush=True)
                time.sleep(4)
        time.sleep(20 * (rnd + 1))
    raise SystemExit("failed: " + q[:40])


out, seen = [], set()
for k, q in QUERIES.items():
    els = run(q)
    n = 0
    for e in els:
        la, lo = (e.get("lat"), e.get("lon")) if "lat" in e else (e["center"]["lat"], e["center"]["lon"]) if "center" in e else (None, None)
        if la is None or (e["type"], e["id"]) in seen:
            continue
        seen.add((e["type"], e["id"]))
        t = {x: e["tags"][x] for x in KEEP if x in e.get("tags", {})}
        if k == "bus" and "name" not in t:
            t["name"] = "버스정류장"
        out.append([round(la, 5), round(lo, 5), t])
        n += 1
    print(k, n, flush=True)
with open(os.path.join(H, "poi.js"), "w", encoding="utf-8") as f:
    f.write("window.POI=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";")
print("poi.js", len(out))
