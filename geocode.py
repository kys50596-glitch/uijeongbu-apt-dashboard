"""raw.json 의 단지들을 OSM(Photon) 으로 좌표화 -> geo_cache.json  (seq: [lat,lng,정확도])
정확도: 2=단지/지번 일치, 1=도로명(대략), 0=동 중심(대략)"""
import json, os, re, time, urllib.request, urllib.parse
H = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'uijeongbu-apt-dashboard/1.0'}
BB = '&bbox=127.00,37.67,127.15,37.80'
def g(q, need=None):
    u = 'https://photon.komoot.io/api/?limit=5&lat=37.738&lon=127.045' + BB + '&q=' + urllib.parse.quote(q)
    for _ in range(3):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
            time.sleep(0.35)
            for f in r['features']:
                n = f['properties'].get('name', '')
                if need is None or need(n):
                    lo, la = f['geometry']['coordinates']
                    return [la, lo]
            return None
        except Exception:
            time.sleep(3)
d = json.load(open(os.path.join(H, 'raw.json'), encoding='utf-8'))
p = os.path.join(H, 'geo_cache.json')
c = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
dong = {}
norm = lambda s: re.sub(r'[\s()·\-]|아파트|\d*단지|\d*차', '', s)
for a in d['apts']:
    if a['seq'] in c: continue
    base = re.sub(r'\(.*?\)', '', a['name']).strip(); nb = norm(base)
    ok = lambda n: bool(nb) and (nb[:4] in norm(n) or norm(n)[:4] in nb)
    res = None
    for q in (a['name'], base, base + ' 의정부'):
        r = g(q, ok)
        if r: res = r + [2]; break
    if not res and a['road']:
        r = g('의정부시 ' + a['road'] + ' ' + a['roadNo'])
        if r: res = r + [1]
    if not res:
        if a['dong'] not in dong: dong[a['dong']] = g('의정부시 ' + a['dong'])
        r = dong[a['dong']]
        if r: res = r + [0]
    if res: c[a['seq']] = res
    json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(c), a['name'], res, flush=True)
