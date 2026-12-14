"""raw.json + geo_cache.json -> data.js (대시보드가 읽는 데이터)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, 'raw.json'), encoding='utf-8'))
p = os.path.join(H, 'geo_cache.json')
geo = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
for a in d['apts']:
    g = geo.get(a['seq'])
    if g:
        a['lat'], a['lng'], a['acc'] = round(g[0], 6), round(g[1], 6), g[2] if len(g) > 2 else 1
# 좌표를 못 찾은 단지: 같은 동에서 찾은 단지들의 중심 + 소량 분산 (정확도 0 = 대략)
import hashlib, collections
by = collections.defaultdict(list)
for a in d['apts']:
    if 'lat' in a: by[a['dong']].append((a['lat'], a['lng']))
allp = [p for v in by.values() for p in v]
for a in d['apts']:
    if 'lat' not in a:
        v = by.get(a['dong']) or allp
        la, ln = sum(x[0] for x in v) / len(v), sum(x[1] for x in v) / len(v)
        h = int(hashlib.md5(a['seq'].encode()).hexdigest(), 16)
        a['lat'], a['lng'], a['acc'] = round(la + ((h % 100) - 50) * 0.00008, 6), round(ln + (((h // 100) % 100) - 50) * 0.0001, 6), 0
with open(os.path.join(H, 'data.js'), 'w', encoding='utf-8') as f:
    f.write('window.DATA=' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';')
print('data.js written; geocoded', sum('lat' in a for a in d['apts']), '/', len(d['apts']))
