#!/usr/bin/env python3
"""깨진 링크, 태그, 제목 점검: python3 build/check.py"""
import glob, json, os, re, sys
from html.parser import HTMLParser
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []; seen = {}
KEEP = json.load(open(R + '/build/titles.json', encoding='utf-8'))   # 원래 제목. 허락 없이 바꾸지 않는다
VOID = set('meta link br input img hr path circle rect ellipse line polygon polyline use'.split())
class P(HTMLParser):
    def __init__(s): super().__init__(); s.st = []; s.err = []
    def handle_starttag(s, t, a):
        if t not in VOID: s.st.append(t)
    def handle_startendtag(s, t, a): pass
    def handle_endtag(s, t):
        if t in VOID: return
        if not s.st or s.st[-1] != t: s.err.append(t)
        else: s.st.pop()
F = [f for f in glob.glob(R + '/*.html') + glob.glob(R + '/*/*.html') if 'google36' not in f]
plain = lambda s: re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', s)).strip()
for f in F:
    n = os.path.relpath(f, R); h = open(f, encoding='utf-8').read()
    if h.count('naver-site-verification') != 1 or 'b20eae483478f5cb51b106cff9eefd90ad1edeef' not in h: bad.append((n, '네이버 태그'))
    if h.count('<h1') != 1: bad.append((n, 'h1 개수'))
    t = re.search('<title>(.*?)</title>', h)[1]
    if t in seen: bad.append((n, '같은 제목', seen[t]))
    seen[t] = n
    if n in KEEP:
        h1 = plain(re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)[1])
        if KEEP[n][0] != t: bad.append((n, '제목이 바뀜', t))
        if plain(KEEP[n][1]).replace(' ', '') != h1.replace(' ', ''): bad.append((n, 'h1이 바뀜', h1, KEEP[n][1]))
    for w in ('이(가)', '은(는)', '을(를)', 'undefined', 'None<'):
        if w in h: bad.append((n, '글 오류', w))
    p = P(); p.feed(h)
    if p.err or p.st: bad.append((n, '태그 짝', p.err[:3], p.st[:3]))
    i = re.findall(r'\bid="([^"]+)"', h)
    if len(i) != len(set(i)): bad.append((n, 'id 중복', {x for x in i if i.count(x) > 1}))
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S): json.loads(j)
    for u in re.findall(r'(?:href|src)="(/[^"]*)"', h):
        q = u.split('?')[0]; a = q.split('#')[1] if '#' in q else ''; q = q.split('#')[0]; g = R + ('/index.html' if q == '/' else q)
        if not os.path.exists(g): bad.append((n, '없는 링크', u))
        elif a and not a.startswith('t-') and 'id="%s"' % a not in open(g, encoding='utf-8').read(): bad.append((n, '없는 위치', u))
    m = re.search(r'assets/og/([\w-]+)\.jpg', h)
    if not m or not os.path.exists('%s/assets/og/%s.jpg' % (R, m[1])): bad.append((n, '공유 이미지 없음 (node build/og.js)'))
for u in re.findall(r'<loc>https://escape-seoul\.vercel\.app(/[^<]*)</loc>', open(R + '/sitemap.xml', encoding='utf-8').read()):
    if not os.path.exists(R + ('/index.html' if u == '/' else u)): bad.append(('sitemap', u))
for f in KEEP:
    if not os.path.exists(R + '/' + f): bad.append((f, '페이지가 사라짐'))
print(len(F), '쪽 점검', '문제 없음' if not bad else ''); [print(*b) for b in bad]; sys.exit(bool(bad))
