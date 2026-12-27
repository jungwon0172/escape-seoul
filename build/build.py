#!/usr/bin/env python3
"""서울 방탈출 가이드 만들기: python3 build/build.py (표준 라이브러리만 사용)
내용은 build/content, 화면은 build/static, 안내 문서는 build/pages.py에서 고칩니다. HTML을 직접 고치면 다음 실행 때 사라집니다."""
import html, json, os, re, hashlib, urllib.parse as up
from art import full, A
from pages import *
B = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(B); C = B + '/content/'
SITE = 'https://escape-seoul.vercel.app'; NAME = '서울 방탈출 프랜차이즈 가이드'; TAIL = ' | 서울 방탈출 가이드'; DAY = '2026-12-27'; DK = '2026년 12월 27일'
x = lambda s: html.escape(str(s), quote=True)
rd = lambda f: open(C + f, encoding='utf-8').read()
rows = lambda f: [l.split('|') for l in rd(f).splitlines() if l.strip() and l[0] != '#']
T0 = json.load(open(B + '/titles.json', encoding='utf-8'))
G = {'h': '공포', 'm': '추리', 't': '스릴러', 's': 'SF', 'f': '판타지', 'e': '감성·드라마', 'c': '코믹', 'a': '모험', 'i': '잠입', 'p': '문제방', 'x': '장르 미확인'}
FEAR = {'h': 3, 't': 1, 'i': 1}
AN = {**{k: v[0] for k, v in AREAS.items()}, 'sillim': '신림', 'seongsu': '성수'}
def josa(w, a, b):
    c = ord(w[-1]) - 0xAC00
    return w + (a if 0 <= c < 11172 and c % 28 else b)
# ---------- 자료 읽기 ----------
BR, BO = {}, []
for r in rows('branches.txt'):
    r += [''] * (10 - len(r)); b = dict(zip('id brand name area addr tel st src open note'.split(), r)); b['th'] = []; BR[b['id']] = b; BO.append(b)
TH, TI, cur = [], {}, ''
for l in rd('themes.txt').splitlines():
    if not l or l[0] == '#': continue
    if l[0] == '@': cur = l[1:]; continue
    r = l.split('|'); g = r[2].split(','); p = (r[5].split('-') + [''])[:2] if r[5] else ['', '']
    t = dict(id=r[0], n=r[1], g=g, mi=int(r[3] or 0), d=float(r[4] or 0), p=[int(p[0] or 0), int(p[1] or 0)], w=int(r[6] or 0), k=r[7], b=cur)
    t['fe'] = max(FEAR.get(k, 0) for k in g) if g != ['x'] else -1
    assert r[0] not in TI, r[0]; TH.append(t); TI[r[0]] = t; BR[cur]['th'].append(t)
BD = {}
for blk in re.split(r'(?m)^=', rd('brands.txt'))[1:]:
    L = blk.strip().split('\n'); i, n, en, u = L[0].split('|')[:4]; d = dict(id=i, n=n, en=en, u=u)
    for l in L[1:]: k, v = l.split('=', 1); d[k] = v
    d['pick'] = [q.split(':', 1) for q in d['pick'].split('|')]; d['rule'] = d['rule'].split('|')
    d['faq'] = [q.split('>', 1) for q in d['faq'].split('|')]; d['src'] = [q.split('>', 1) for q in d['src'].split('|')]
    d['br'] = [b for b in BO if b['brand'] == i]; d['th'] = [t for b in d['br'] for t in b['th']]; BD[i] = d
GD = []
for blk in re.split(r'(?m)^=', rd('guides.txt'))[1:]:
    h, body = blk.strip().split('\n', 1); s, c, t, ds = h.split('|'); GD.append(dict(s=s, c=c, t=t, d=ds, b=body))
AW = []
for blk in re.split(r'(?m)^=', '\n'.join(l for l in rd('awards.txt').splitlines() if not l.startswith('#')))[1:]:
    L = blk.strip().split('\n'); h = L[0].split('|'); AW.append((h[0], h[1], [q.split('>', 1) for q in h[2:]], [l.split('|') for l in L[1:]]))
WON = {}
for y, _, _, L in AW:
    for r in L:
        if r[4] and '언급' not in r[0]: WON.setdefault(r[4], []).append(f'{y} {r[0]}')
NEWS, INDIE, GLO, CHK, COURSE = rows('news.txt'), rows('indie.txt'), rows('glossary.txt'), rows('checklist.txt'), rows('courses.txt')
NEWS.sort(key=lambda r: r[0], reverse=True)
# ---------- 조각 ----------
def md(s):
    f = lambda v: re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', x(v).replace('&#x27;', "'")); o = []; ul = 0
    for l in s.split('\n'):
        if l.startswith('- '):
            if not ul: o.append('<ul>'); ul = 1
            o.append(f'<li>{f(l[2:])}</li>'); continue
        if ul: o.append('</ul>'); ul = 0
        if l.strip(): o.append(f'<h2>{f(l[3:])}</h2>' if l.startswith('## ') else f'<p>{f(l)}</p>')
    return ''.join(o) + ('</ul>' if ul else '')
ic = lambda n: f'<svg class="i" aria-hidden="true"><use href="/assets/art.svg#i-{n}"/></svg>'
pic = lambda n, c='': f'<svg class="pic {c}" aria-hidden="true"><use href="/assets/art.svg#{n}"/></svg>'
fmt = lambda d: ('%g' % d)
def locks(d): return f'<span class="lv" title="난이도 {fmt(d)} / 5"><span class="sr">난이도 {fmt(d)}</span>' + ''.join(f'<i class="{"on" if n <= d else "hf" if n - .5 <= d else ""}">{ic("lock")}</i>' for n in range(1, 6)) + '</span>' if d else '<span class="un">난이도 확인 필요</span>'
def ghosts(f): return '<span class="un">공포 여부 확인 필요</span>' if f < 0 else '<span class="nof">공포 장르 아님</span>' if f == 0 else f'<span class="gh" title="장르로 나눈 표시"><span class="sr">공포 표시 {f} / 3</span>' + ''.join(f'<i class="{"on" if n <= f else ""}">{ic("ghost")}</i>' for n in (1, 2, 3)) + '</span>'
def ppl(p): return '' if not p[0] else f'{p[0]}명 이상' if not p[1] else f'{p[0]}~{p[1]}명' if p[0] != p[1] else f'{p[0]}명'
won = lambda w: f'{w:,}원'
STN = {'o': ('o', '운영 중'), 'q': ('q', '확인 필요')}
def card(t, h='h3', anchor=True):
    b = BR[t['b']]; g = t['g'][0]; z = [f'{t["mi"]}분' if t['mi'] else '', ppl(t['p']), won(t['w']) if t['w'] else '']
    aw = f'<p class="aw">{x(WON[t["id"]][0])}</p>' if t['id'] in WON else ''
    return (f'<article class="tc g-{g}"{f' id="t-{t["id"]}"' if anchor else ""} data-t="{t["id"]}"><div class="art">{pic("g-" + g)}<span class="gn">{"·".join(G[k] for k in t["g"])}</span></div><div class="tb"><{h}><button type="button" data-open="{t["id"]}">{x(t["n"])}</button></{h}>'
            f'<p class="wh">{x(b["name"])}</p>{aw}<p class="fa">{" · ".join(q for q in z if q) or "시간·요금 확인 필요"}</p><p class="mt">{locks(t["d"])}{ghosts(t["fe"])}</p></div><button class="sv" type="button" data-save="{t["id"]}" aria-pressed="false" aria-label="{x(t["n"])} 저장">{ic("save")}</button></article>')
def maps(b):
    if not b['addr']: return f'<a class="btn s" href="https://map.naver.com/p/search/{up.quote(b["name"])}" target="_blank" rel="noopener">이름으로 지도 찾기</a>'
    a = re.sub(r' (지하 ?\d*층?|\d+(·\d+)?층|\d+호|별관.*|코스모스.*)(.*)$', '', b['addr'])
    return f'<a class="btn s" href="https://map.naver.com/p/search/{up.quote(a)}" target="_blank" rel="noopener">네이버 지도</a><a class="btn s" href="https://map.kakao.com/?q={up.quote(a)}" target="_blank" rel="noopener">카카오맵 길찾기</a><button class="btn s" type="button" data-copy="{x(b["addr"])}">주소 복사</button>'
def branch(b, h='h3'):
    s = STN[b['st']]; ad = f'<p class="ad">{x(b["addr"])}</p>' if b['addr'] else '<p class="ad miss">주소를 확인하지 못했어요. 공식 사이트에서 확인하세요.</p>'
    li = ''.join(f'<li><a href="/themes.html#t-{t["id"]}">{x(t["n"])}</a><span>{" · ".join(q for q in (G[t["g"][0]] if t["g"] != ["x"] else "", str(t["mi"]) + "분" if t["mi"] else "", "난이도 " + fmt(t["d"]) if t["d"] else "", won(t["w"]) if t["w"] else "") if q) or "세부 정보 확인 필요"}</span></li>' for t in b['th'])
    return (f'<section class="br" id="{b["id"]}"><div class="bh"><{h}>{x(b["name"])}</{h}><span class="st {s[0]}">{s[1]}</span></div>{ad}' + (f'<p class="ad">전화 <a href="tel:{b["tel"]}">{b["tel"]}</a></p>' if b['tel'] else '') + (f'<p class="nt">{x(b["note"])}</p>' if b['note'] else '')
            + f'<div class="row">{maps(b)}</div>' + (f'<ul class="tl">{li}</ul>' if li else '<p class="nt">확인된 테마가 아직 없습니다.</p>') + f'<p class="ck">마지막 확인 {DAY.replace("-", ".")}' + (f' · 주소 근거: {x(b["src"])}' if b['src'] else '') + '</p></section>')
def faq(L): return '<div class="faq">' + ''.join(f'<details><summary>{x(q)}</summary><p>{x(a)}</p></details>' for q, a in L) + '</div>'
def head2(ko, en, sub=''): return f'<div class="hd"><h2>{ko}<small lang="en">{en}</small></h2>{f"<p>{sub}</p>" if sub else ""}</div>'
gcard = lambda g: f'<a class="gc" href="/guide/{g["s"]}.html"><b>{x(g["t"])}</b><span>{x(g["d"])}</span></a>'
# ---------- 틀 ----------
V = hashlib.md5(b''.join(open(B + '/static/' + f, 'rb').read() for f in ('style.css', 'app.js')) + full().encode() + rd('themes.txt').encode() + rd('branches.txt').encode()).hexdigest()[:8]
NAV = [('/themes.html', '테마 찾기'), ('/map.html', '지도'), ('/brands.html', '전체 브랜드'), ('/awards.html', '수상작'), ('/guide.html', '가이드'), ('/tools.html', '도구')]
TAB = [('/', 'home', '홈'), ('/themes.html', 'find', '찾기'), ('/map.html', 'map', '지도'), ('/my.html', 'save', '저장'), ('/log.html', 'log', '기록')]
MAP, OG = [], []
def page(path, title, desc, body, crumb=None, index=True, og=None, js=False, ld=None, typ='website'):
    url = '/' if path == 'index.html' else '/' + path; o = og[0] if og else 'home'
    if og: OG.append(dict(id=og[0], a=og[1], g=og[2], t=og[3], s=og[4]))
    cr = ''; lds = list(ld or [])
    if crumb is not None:
        c = [('홈', '/')] + crumb + [(re.sub('<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', body, re.S)[1]).strip(), url)]
        cr = '<nav class="cr" aria-label="현재 위치"><ol>' + ''.join(f'<li><a href="{u}">{x(n)}</a></li>' if i < len(c) - 1 else f'<li aria-current="page">{x(n)}</li>' for i, (n, u) in enumerate(c)) + '</ol></nav>'
        lds.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(c)]})
    cur = lambda u: ' aria-current="page"' if u == url else ''
    img = f'{SITE}/assets/og/{o}.jpg'
    h = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{x(title)}</title>
<meta name="description" content="{x(desc)}">
<meta name="robots" content="{'index, follow, max-image-preview:large, max-snippet:-1' if index else 'noindex, follow'}">
<meta name="theme-color" content="#1B1D24">
<meta name="naver-site-verification" content="b20eae483478f5cb51b106cff9eefd90ad1edeef">
<meta name="google-adsense-account" content="ca-pub-2557338953436433">
<link rel="canonical" href="{SITE}{url}">
<meta property="og:type" content="{typ}"><meta property="og:locale" content="ko_KR"><meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{x(title)}"><meta property="og:description" content="{x(desc)}"><meta property="og:url" content="{SITE}{url}">
<meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/manifest.webmanifest">
<link rel="preload" href="/assets/fonts/song.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css?v={V}">
<script>try{{var r=document.documentElement,l=localStorage;if(l.getItem('esc.theme')==='"light"')r.dataset.theme='light';if(l.getItem('esc.big')==='true')r.setAttribute('data-big','')}}catch(e){{}}</script>
{''.join('<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', **d}, ensure_ascii=False).replace('</', '<\\/') + '</script>' for d in lds)}
</head>
<body>
<a class="skip" href="#main">본문 바로가기</a>
<header class="top"><div class="w"><a class="logo" href="/"><span aria-hidden="true">✦</span> {NAME}</a><nav aria-label="주요 메뉴">{''.join(f'<a href="{u}"{cur(u)}>{n}</a>' for u, n in NAV)}</nav><div class="tg"><button type="button" data-big-btn aria-label="글자 크게">가</button><button type="button" data-theme-btn aria-label="화면 밝기 바꾸기"><svg class="i" viewBox="0 0 18 18" aria-hidden="true"><path d="M9 1a8 8 0 1 0 0 16zM10 1.100v15.800A8 8 0 0 0 10 1.100z"/></svg></button></div></div></header>
<main id="main" tabindex="-1">{body.replace('<!--cr-->', cr)}</main>
<footer class="ft"><div class="w fg"><div><p class="fl">{NAME}</p><p>일행에게 맞는 방탈출을 고르도록 돕는 비공식 정보 사이트입니다. 예약하기 전에 매장의 공식 안내를 확인하세요.</p><p>마지막 확인 {DAY}</p></div>
<div><p class="fh">지역</p>{''.join(f'<a href="/area/{k}.html">{v[0]} 방탈출</a>' for k, v in AREAS.items())}</div><div><p class="fh">고르기</p><a href="/pick.html">나에게 맞는 테마</a><a href="/who.html">일행별 추천</a><a href="/booking.html">예약 시간표</a><a href="/courses.html">연방 코스</a><a href="/indie.html">다른 매장</a><a href="/news.html">소식</a></div><div><p class="fh">사이트</p><a href="/about.html">소개</a><a href="/contact.html">문의</a><a href="/privacy.html">개인정보처리방침</a><a href="/terms.html">이용약관</a><button type="button" data-ckopen>광고 쿠키 설정</button></div></div><p class="w cp">&copy; 2026 {NAME}</p></footer>
<nav class="tab" aria-label="빠른 메뉴">{''.join(f'<a href="{u}"{cur(u)}>{ic(i)}<span>{n}</span></a>' for u, i, n in TAB)}</nav>
<div class="ckb" id="ck" role="region" aria-label="광고 쿠키 안내" hidden><div class="w"><p>광고를 보여 주기 위해 쿠키를 써도 될까요? 거부해도 모든 기능을 쓸 수 있어요. <a href="/privacy.html">자세히</a></p><div class="row"><button class="btn" type="button" data-ck="no">거부</button><button class="btn p" type="button" data-ck="yes">허용</button></div></div></div>
<script src="/assets/data.js?v={V}" defer></script>
<script src="/assets/app.js?v={V}" defer></script>
</body>
</html>'''
    f = f'{R}/{path}'; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w', encoding='utf-8').write(h)
    if index: MAP.append(url)
def pg(inner, nar=0): return f'<div class="w pg{" nar" if nar else ""}"><!--cr-->{inner}</div>'
h1 = lambda t, s='': f'<h1>{t}</h1>' + (f'<p class="sub">{s}</p>' if s else '')
NB, NS, NT = len(BD), len(BO), len(TH)
# ---------- 첫 화면 ----------
t = T0['index.html']; top = ['ayako', 'fly-me', 'kabut', 'survivor', 'eoduksini', 'bob']
body = f'''<section class="hero"><div class="w"><div class="fold"><span class="ftab">서울 사건 기록</span><div class="fin"><div class="fx"><h1>{t[1]}</h1><p>테마 {NT}종을 장르, 난이도, 인원, 요금으로 비교하고 우리 일행에게 맞는 방을 고르세요.</p>
<form class="srch" action="/themes.html" role="search"><input name="q" type="search" aria-label="테마 찾기" placeholder="테마, 브랜드, 동네 이름"><button class="btn ink">찾기</button></form></div><div class="stamp" aria-hidden="true"><b>확인한 날</b><span>{DAY.replace("-", ".")}</span></div></div></div>
<div class="clues"><a href="/themes.html?set=first">{pic('s4')}<b>처음이에요</b><span>난이도 3 이하, 무섭지 않은 테마</span></a><a href="/themes.html?set=calm">{pic('g-h')}<b>무서운 건 싫어요</b><span>공포와 스릴러를 뺀 테마</span></a><a href="/themes.html?set=two">{pic('g-e')}<b>둘이 가요</b><span>두 명 예약을 받는 테마</span></a></div></div></section>
<section class="w sec">{head2('수상작부터 살펴보기', 'Award winners', '한국 방탈출 어워즈에서 상을 받고 지금도 예약 목록에 있는 테마입니다.')}<div class="grid">{''.join(card(TI[i]) for i in top)}</div><p class="more"><a href="/awards.html">연도별 수상작 모두 보기</a></p></section>
<section class="w sec">{head2('지역별로 보기', 'By area')}<div class="areas">{''.join(f'<a href="/area/{k}.html"><b>{v[0]}</b><span>{len([b for b in BO if b["area"] == k])}개 지점, 테마 {sum(len(b["th"]) for b in BO if b["area"] == k)}종</span><small>{" · ".join(dict.fromkeys(BD[b["brand"]]["n"] for b in BO if b["area"] == k))}</small></a>' for k, v in AREAS.items())}</div></section>
<section class="w sec">{head2('브랜드 전체 목록', 'File index')}<div class="bl">{''.join(f'<a href="/brand/{d["id"]}.html"><b>{d["n"]}</b><span>{x(d["tag"])}</span><small>{len(d["br"])}개 지점 · 테마 {len(d["th"])}종 · {" · ".join(dict.fromkeys(AN[b["area"]] for b in d["br"]))}</small></a>' for d in BD.values())}</div></section>
<section class="w sec two"><div>{head2('처음 가는 날의 순서', 'First visit')}<ol class="mini">{''.join(f'<li>{pic("s" + str(i + 1))}<span>{a}</span></li>' for i, (a, _, _) in enumerate(STEPS))}</ol><p class="more"><a href="/first.html">그림으로 자세히 보기</a></p></div><div>{head2('새 소식', 'News')}<ul class="nw">{''.join(f'<li><small>{n[0].replace("-", ".")} {n[1]}</small><a href="/news.html">{x(n[2])}</a></li>' for n in NEWS[:4])}</ul></div></section>
<section class="w sec">{head2('읽고 가면 좋은 글', 'Guides')}<div class="gg">{''.join(gcard(g) for g in GD[:6])}</div><p class="more"><a href="/guide.html">가이드 {len(GD)}편 모두 보기</a></p></section>
<section class="w sec">{head2('자주 묻는 질문', 'FAQ')}{faq(FAQ)}</section>'''
page('index.html', t[0], f'서울 방탈출 프랜차이즈 9곳의 테마 {NT}종을 강남·홍대·신촌 등 지역별로 정리했습니다. 난이도, 공포, 인원, 요금, 지점 주소와 어워즈 수상 이력을 비교하세요.', body, og=('home', 'g-m', 'm', '서울 방탈출 프랜차이즈 가이드', f'테마 {NT}종 · 난이도 · 공포 · 인원 · 요금'),
     ld=[{'@type': 'WebSite', 'name': NAME, 'alternateName': 'Seoul Escape Room Guide', 'url': SITE + '/', 'inLanguage': 'ko-KR', 'potentialAction': {'@type': 'SearchAction', 'target': SITE + '/themes.html?q={q}', 'query-input': 'required name=q'}}, {'@type': 'ItemList', 'name': '서울 방탈출 프랜차이즈 목록', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': d['n'], 'url': f'{SITE}/brand/{d["id"]}.html'} for i, d in enumerate(BD.values())]}])
# ---------- 테마 찾기 ----------
sel = lambda n, l, o: f'<label>{l}<select name="{n}">' + ''.join(f'<option value="{v}">{x(s)}</option>' for v, s in o) + '</select></label>'
flt = ('<form class="flt" id="flt"><label class="q">이름으로 찾기<input name="q" type="search" placeholder="테마, 브랜드, 지점"></label>' + sel('a', '지역', [('', '전체')] + list(AN.items())) + sel('g', '장르', [('', '전체')] + list(G.items())) + sel('n', '인원', [('', '상관없음')] + [(str(i), f'{i}명') for i in range(1, 7)])
       + sel('d', '난이도', [('', '전체'), ('3', '3 이하'), ('4', '4 이하'), ('5', '4 이상만')]) + sel('w', '1인 요금', [('', '전체'), ('25000', '2만 5천 원까지'), ('30000', '3만 원까지')]) + sel('m', '시간', [('', '전체'), ('60', '60분 이하'), ('75', '75분 이하'), ('76', '76분 이상')]) + sel('b', '브랜드', [('', '전체')] + [(k, d['n']) for k, d in BD.items()]) + sel('o', '순서', [('', '정보가 많은 순'), ('w', '요금 낮은 순'), ('d', '난이도 낮은 순'), ('n', '이름순')])
       + '<div class="chips"><label><input type="checkbox" name="f"><span>공포·스릴러 빼기</span></label><label><input type="checkbox" name="aw"><span>수상작만</span></label><button type="reset" class="btn s">조건 지우기</button></div></form>')
srt = sorted(TH, key=lambda t: -((t['id'] in WON) * 3 + bool(t['mi']) + bool(t['d']) + bool(t['w']) + bool(t['k']) + (t['g'] != ['x'])))
page('themes.html', '서울 방탈출 테마 찾기: 지역·장르·인원·난이도' + TAIL, f'서울 방탈출 테마 {NT}종을 지역, 장르, 인원, 난이도, 요금, 공포 여부로 골라 보세요.', pg(h1('테마 찾기', f'서울 테마 {NT}종입니다. 이름을 누르면 주소와 근거까지 볼 수 있어요.') + flt + '<p class="cnt" id="cnt" role="status"></p><div class="grid" id="list">' + ''.join(card(t, 'h2') for t in srt) + f'</div><div class="none" id="none" hidden><p><b>조건에 맞는 테마가 없어요.</b></p><p>인원이나 요금 조건을 하나만 풀어 보세요.</p></div><p class="gu">자물쇠는 매장이나 예약 정보 사이트에 적힌 난이도(5점 만점)입니다. 유령은 장르로 나눈 표시이며 매장이 정한 공포도가 아닙니다. 요금은 {DK}에 확인한 1인 기준이며 인원과 요일에 따라 달라질 수 있습니다.</p>'), crumb=[], og=('themes', 'g-p', 'p', '서울 방탈출 테마 찾기', f'{NT}종을 조건으로 골라 보기'))
# ---------- 브랜드 ----------
for d in BD.values():
    f = f'brand/{d["id"]}.html'; t = T0[f]; ar = list(dict.fromkeys(AN[b['area']] for b in d['br'])); kw = [t_ for t_ in d['th'] if t_['w']]
    pr = f'{won(min(k["w"] for k in kw))}부터' if kw else '확인 필요'; aw = [(TI[i], w) for i, w in WON.items() if BD[BR[TI[i]['b']]['brand']] is d]
    body = pg(f'<h1>{t[1]}</h1><p class="en" lang="en">{d["en"]}</p><p class="lead">{x(d["desc"])}</p><dl class="facts"><div><dt>서울 지점</dt><dd>{len(d["br"])}곳</dd></div><div><dt>지역</dt><dd>{" · ".join(ar)}</dd></div><div><dt>테마</dt><dd>{len(d["th"])}종</dd></div><div><dt>1인 요금</dt><dd>{pr}</dd></div></dl>'
        f'<div class="fit"><section><h2>이런 사람에게 맞아요</h2><p>{x(d["good"])}</p></section><section class="no"><h2>이런 사람에게는 안 맞아요</h2><p>{x(d["bad"])}</p></section></div>'
        f'{head2("먼저 볼 테마", "Our picks", "공개 자료를 비교해 고른 편집 의견입니다.")}<div class="picks">' + ''.join(f'<div>{card(TI[i], anchor=False)}<p>{x(w)}</p></div>' for i, w in d['pick']) + '</div>'
        + (f'{head2("수상 이력", "Awards")}<ul class="awl">' + ''.join(f'<li><a href="/themes.html#t-{t_["id"]}">{x(t_["n"])}</a><span>{x(", ".join(w))}</span></li>' for t_, w in aw) + '</ul>' if aw else '')
        + f'{head2("서울 지점과 테마", "Branches")}<div class="brs">' + ''.join(branch(b) for b in d['br']) + f'</div>{head2("예약과 이용 규칙", "Rules")}<ul class="rule">' + ''.join(f'<li>{x(r)}</li>' for r in d['rule']) + f'</ul><div class="row"><a class="btn p" href="{x(d["u"])}" target="_blank" rel="noopener">공식 사이트에서 예약</a><a class="btn" href="/booking.html">브랜드별 예약 시간표</a><a class="btn" href="/compare.html?b={d["id"]}">다른 브랜드와 비교</a></div>'
        + f'{head2("자주 묻는 질문", "FAQ")}{faq(d["faq"])}{head2("참고 자료", "Sources")}<ul class="src">' + ''.join(f'<li><a href="{x(u)}" target="_blank" rel="noopener">{x(n)}</a></li>' for n, u in d['src']) + f'</ul><p class="ck">{DK}에 확인했습니다. 다르면 <a href="/contact.html">알려 주세요</a>.</p>')
    page(f, t[0], f'{d["n"]} 서울 {" · ".join(ar)} 지점 {len(d["br"])}곳의 주소와 테마 {len(d["th"])}종, 난이도, 요금, 예약 규칙을 정리했습니다.', body, crumb=[('전체 브랜드', '/brands.html')], og=(d['id'], 'g-' + TI[d['pick'][0][0]]['g'][0], TI[d['pick'][0][0]]['g'][0], t[1], f'서울 지점 {len(d["br"])}곳 · 테마 {len(d["th"])}종'), ld=[{'@type': 'Organization', 'name': d['n'], 'alternateName': d['en'], 'url': d['u'], 'location': [{'@type': 'Place', 'name': b['name'], 'address': b['addr']} for b in d['br'] if b['addr']]}])
t = T0['brands.html']; T_ = '<table class="cmpt"><thead><tr><th>브랜드</th><th>지역</th><th>지점</th><th>테마</th><th>1인 요금</th><th>많은 장르</th></tr></thead><tbody>'
def rng(d): k = [q['w'] for q in d['th'] if q['w']]; return f'{won(min(k))} ~ {won(max(k))}' if k and min(k) != max(k) else won(k[0]) if k else '확인 필요'
def gtop(d):
    c = {}; [c.__setitem__(k, c.get(k, 0) + 1) for q in d['th'] for k in q['g'] if k != 'x']; return ', '.join(G[k] for k in sorted(c, key=lambda k: -c[k])[:3]) or '확인 필요'
for d in BD.values(): T_ += f'<tr><th scope="row"><a href="/brand/{d["id"]}.html">{d["n"]}</a></th><td data-l="지역">{" · ".join(dict.fromkeys(AN[b["area"]] for b in d["br"]))}</td><td data-l="지점">{len(d["br"])}곳</td><td data-l="테마">{len(d["th"])}종</td><td data-l="1인 요금">{rng(d)}</td><td data-l="많은 장르">{gtop(d)}</td></tr>'
page('brands.html', t[0], '서울 방탈출 프랜차이즈 9곳을 지역, 지점 수, 테마 수, 요금, 장르로 비교합니다.', pg(h1(t[1], '아홉 브랜드의 규모와 요금, 자주 다루는 장르를 비교하세요.') + T_ + '</tbody></table><div class="row"><a class="btn p" href="/compare.html">두세 곳 골라 나란히 비교</a><a class="btn" href="/indie.html">다른 매장 보기</a></div>' + head2('지역별로 찾기', 'By area') + ''.join(f'<section class="ab" id="area-{k}"><h3>{n}</h3><div class="row">' + ''.join(f'<a class="btn" href="/brand/{b}.html">{BD[b]["n"]}</a>' for b in dict.fromkeys(q['brand'] for q in BO if q['area'] == k)) + (f'<a href="/area/{k}.html">{n} 자세히</a>' if k in AREAS else '') + '</div></section>' for k, n in AN.items())), crumb=[], og=('brands', 'g-x', 'x', '서울 방탈출 프랜차이즈 9곳', '지점 · 테마 · 요금 비교'))
# ---------- 지역 ----------
def course(c):
    a, b = TI[c[3]], TI[c[5]]; ba, bb = BR[c[2]], BR[c[4]]; tot = a['mi'] + b['mi'] + 60 + 20; cost = a['w'] + b['w']
    li = lambda t, b_: f'<li><b><a href="/themes.html#t-{t["id"]}">{x(t["n"])}</a></b><span>{x(b_["name"])}, {t["mi"]}분{", " + won(t["w"]) if t["w"] else ""}</span></li>'
    return f'<article class="co"><h3>{x(c[0])}</h3><p>{x(c[6])}</p><ol>{li(a, ba)}<li class="rest"><span>쉬는 시간 60분 이상</span></li>{li(b, bb)}</ol><p class="ck">안내 시간까지 약 {tot // 60}시간 {tot % 60}분, 1인 {won(cost)}</p></article>'
for k, (n, lo, la, intro, tips) in AREAS.items():
    f = f'area/{k}.html'; L = [b for b in BO if b['area'] == k]; bn = list(dict.fromkeys(b['brand'] for b in L)); ths = [t_ for b in L for t_ in b['th']]
    t = T0.get(f) or [f'{n} 방탈출 카페 프랜차이즈 {len(bn)}곳 — 지점·테마' + TAIL, f'{n} 방탈출 카페 프랜차이즈']; ez = sorted([q for q in ths if q['d'] and q['d'] <= 3 and q['fe'] == 0 and q['w'] and BR[q['b']]['st'] == 'o'], key=lambda q: (q['d'], q['w']))[:3]
    ind = [r for r in INDIE if r[1] == n]; cs = [c for c in COURSE if c[1] == k]
    body = pg(f'<h1>{t[1]}</h1><p class="lead">{x(intro)}</p><p class="row">' + ''.join(f'<a class="btn s" href="/brand/{b}.html">{BD[b]["n"]}</a>' for b in bn) + f'</p>' + (head2(f'{n}에서 처음이라면', 'Start here', '난이도 3 이하이고 공포가 아닌 테마 가운데 요금이 낮은 순서입니다.') + '<div class="grid">' + ''.join(card(q) for q in ez) + '</div>' if ez else '')
        + head2('가기 전에 알아 두세요', 'Tips') + '<ul class="rule">' + ''.join(f'<li>{x(q)}</li>' for q in tips) + '</ul>' + head2(f'{n} 지점과 테마', 'Branches') + '<div class="brs">' + ''.join(branch(b) for b in L) + '</div>' + (head2('연달아 하기 좋은 코스', 'Two in a row') + '<div class="cos">' + ''.join(map(course, cs)) + '</div>' if cs else '')
        + (head2('아홉 브랜드 밖의 매장', 'More rooms') + '<ul class="awl">' + ''.join(f'<li><a href="/indie.html">{x(r[0])}</a><span>{x(r[3])}</span></li>' for r in ind) + '</ul>' if ind else '') + f'<p class="row"><a class="btn p" href="/themes.html?a={k}">{n} 테마 조건으로 고르기</a>' + ''.join(f'<a class="btn" href="/area/{q}.html">{AREAS[q][0]}</a>' for q in AREAS if q != k) + '</p>')
    page(f, t[0], f'{n} 방탈출 지점 {len(L)}곳의 주소와 테마 {len(ths)}종, 처음 가기 좋은 테마와 길 안내를 정리했습니다.', body, crumb=[('전체 브랜드', '/brands.html')], og=('area-' + k, 'g-' + (ez[0]['g'][0] if ez else 'x'), ez[0]['g'][0] if ez else 'x', f'{n} 방탈출', f'지점 {len(L)}곳 · 테마 {len(ths)}종'))
# ---------- 지도 ----------
geo = json.load(open(C + 'gu.json')); W, H = 1000, 830; x0, x1, y0, y1 = 126.76, 127.19, 37.425, 37.705
px = lambda lo, la: (round((lo - x0) / (x1 - x0) * W, 1), round((y1 - la) / (y1 - y0) * H, 1))
gp = ''.join('<path class="g" d="' + ''.join('M' + ' '.join('%s,%s' % px(*q) for q in r) + 'z' for r in g) + f'"><title>{n}</title></path>' for n, g in geo.items()); rv = 'M' + ' '.join('%s,%s' % px(*q) for q in RIVER)
PIN = {**{k: (v[1], v[2]) for k, v in AREAS.items()}, 'sillim': (126.929, 37.4842), 'seongsu': (127.052, 37.5447)}; OFF = {'sinchon': (30, -40), 'hongdae': (-24, 8), 'seongsu': (-26, -44), 'geondae': (34, -4), 'jamsil': (20, 10)}; pins = ''
for k, (lo, la) in PIN.items():
    X, Y = px(lo, la); a, b = OFF.get(k, (0, 0)); X += a; Y += b; c = len([q for q in BO if q['area'] == k]); pins += f'<g class="pn" data-a="{k}" role="button" tabindex="0" aria-pressed="false" aria-label="{AN[k]} 지점 {c}곳 보기"><circle cx="{X:.0f}" cy="{Y:.0f}" r="25"/><text x="{X:.0f}" y="{Y + 6:.0f}">{c}</text><text class="nm" x="{X:.0f}" y="{Y + (-34 if k in ("sinchon", "seongsu") else 46):.0f}">{AN[k]}</text></g>'
page('map.html', '서울 방탈출 지도: 지점 한눈에 보기' + TAIL, f'서울 방탈출 프랜차이즈 지점 {NS}곳을 동네별 지도로 보고 주소와 길찾기로 이어집니다.', pg(h1('서울 방탈출 지도', '동그라미를 누르면 그 동네 지점이 나와요. 숫자는 지점 수입니다.') + f'<div class="mapw"><svg class="map" id="map" viewBox="60 180 860 640" role="group" aria-label="서울 동네 지도">{gp}<path class="rv" d="{rv}"/>{pins}</svg><div id="mres" aria-live="polite">' + ''.join(f'<section data-m="{k}"{"" if k == "gangnam" else " hidden"}><h2>{n} 지점</h2><ul class="ml">' + ''.join(f'<li><b><a href="/brand/{b["brand"]}.html#{b["id"]}">{x(b["name"])}</a></b><span>{x(b["addr"] or "주소 확인 필요")}</span><div class="row">{maps(b)}</div></li>' for b in BO if b['area'] == k) + '</ul></section>' for k, n in AN.items()) + '</div></div><p class="gu">동그라미는 동네를 대표하는 자리입니다. 정확한 길은 지점마다 있는 지도 버튼으로 확인하세요. 구 경계: 통계청 자료(southkorea/seoul-maps).</p>'), crumb=[], og=('map', 'g-a', 'a', '서울 방탈출 지도', f'지점 {NS}곳을 동네별로'))
# ---------- 수상작, 코스, 일행, 예약, 소식, 다른 매장 ----------
page('awards.html', '한국 방탈출 어워즈 수상작 모음 (2021~2026)' + TAIL, '한국 방탈출 어워즈 2021년부터 2026년까지의 부문별 수상작과 매장을 연도별로 모았습니다.', pg(h1('방탈출 어워즈 수상작', '2021년부터 2026년까지 확인한 부문과 매장입니다. 이름에 줄이 있는 테마는 눌러서 자세히 볼 수 있어요.') + '<nav class="row" aria-label="연도">' + ''.join(f'<a class="btn s" href="#y{a[0]}">{a[0]}년</a>' for a in AW) + '</nav>' + ''.join(f'<section class="yr" id="y{y}"><h2>{y}년</h2><p>{x(ds)}</p><table class="tbl aw3"><thead><tr><th>부문</th><th>테마</th><th>매장</th></tr></thead><tbody>' + ''.join('<tr><th scope="row">' + x(r[0]) + '</th><td>' + (f'<a href="/themes.html#t-{r[4]}">{x(r[1])}</a>' if r[4] else x(r[1] or '매장에 주는 상')) + '</td><td>' + x((r[2] or '매장 확인 필요') + (f' ({r[3]})' if r[3] else '')) + '</td></tr>' for r in L) + '</tbody></table><p class="ck">출처: ' + ', '.join(f'<a href="{x(u)}" target="_blank" rel="noopener">{x(n)}</a>' for n, u in sr) + '</p></section>' for y, ds, sr, L in AW) + '<p><a href="/guide/awards-guide.html">수상작을 고를 때 주의할 점</a>도 함께 읽어 보세요.</p>'), crumb=[], og=('awards', 'g-f', 'f', '방탈출 어워즈 수상작', '2021년부터 2026년까지'))
page('courses.html', '하루 두 번 연방 코스: 가까운 매장 짝' + TAIL, '강남, 홍대, 신촌, 건대에서 걸어서 이어 할 수 있는 방탈출 두 곳을 묶었습니다.', pg(h1('연방 코스', '걸어서 이동할 수 있는 두 테마를 묶었습니다. 두 곳의 빈 시간을 모두 확인한 뒤 예약하세요.') + '<div class="cos">' + ''.join(map(course, COURSE)) + '</div><p><a href="/guide/two-in-a-row.html">순서와 쉬는 시간 정하는 법</a></p>'), crumb=[], og=('courses', 's2', 'a', '하루 두 번, 연방 코스', '걸어서 이어 하는 두 테마'))
page('who.html', '일행별 방탈출 추천: 둘이서·커플·네 명·아이·혼자' + TAIL, '두 명, 연인, 네 명 이상, 아이와 함께, 혼자 갈 때 맞는 서울 방탈출 테마를 이유와 함께 추천합니다.', pg(h1('일행별 추천', '같이 가는 사람에 따라 좋은 테마가 달라집니다. 공개 자료를 비교해 고른 편집 의견입니다.') + ''.join(f'<section class="who">{pic(a)}<div><h2>{n}</h2><p>{x(p)}</p></div></section><div class="picks">' + ''.join(f'<div>{card(TI[i], anchor=False)}<p>{x(w)}</p></div>' for i, w in L) + '</div>' for n, a, p, L in WHO)), crumb=[], og=('who', 'g-e', 'e', '누구와 가나요?', '일행별 방탈출 추천'))
BK = {'beat-phobia': ('매일 하루씩, 일주일 치', '전날 자정까지 취소 가능, 당일 환불 안 됨'), 'key-escape': ('지점마다 다름', '24시간 전까지 전액, 그 뒤 환불 안 됨'), 'danpyeonseon': ('매일 0시에 일주일 뒤 날짜', '24시간 전 전액, 6시간 전까지 25%, 그 뒤 환불 안 됨'), 'jigubyeol': ('밤 10시에 일주일 뒤 날짜', '확인 필요')}
page('booking.html', '방탈출 예약 시간표: 언제 열리고 언제까지 취소되나' + TAIL, '서울 방탈출 브랜드별 예약 오픈 시간과 취소·환불 기준을 한 표로 정리했습니다.', pg(h1('예약 시간표', '예약이 열리는 시간과 취소 기준입니다. 확인하지 못한 곳은 그대로 적었습니다.') + '<table class="cmpt"><thead><tr><th>브랜드</th><th>예약이 열리는 때</th><th>취소와 환불</th><th>예약</th></tr></thead><tbody>' + ''.join(f'<tr><th scope="row"><a href="/brand/{k}.html">{d["n"]}</a></th><td data-l="열리는 때">{BK.get(k, ("확인 필요", ""))[0]}</td><td data-l="취소와 환불">{BK.get(k, ("", "확인 필요"))[1]}</td><td data-l="예약"><a href="{x(d["u"])}" target="_blank" rel="noopener">공식 사이트</a></td></tr>' for k, d in BD.items()) + '</tbody></table>' + head2('키이스케이프 지점별 시간', 'KeyEscape') + '<ul class="tms">' + ''.join(f'<li><b>{b["open"]}</b><span>{x(b["name"].replace("키이스케이프 ", ""))}</span></li>' for b in sorted(BD['key-escape']['br'], key=lambda b: b['open'])) + '</ul><p>공식 예약 안내에 적힌 시간입니다. 며칠 뒤 날짜까지 열리는지는 예약 화면에서 확인하세요.</p><p><a href="/guide/booking.html">인기 테마 예약하는 법</a></p>'), crumb=[], og=('booking', 's1', 's', '방탈출 예약 시간표', '열리는 시간과 취소 기준'))
page('news.html', '방탈출 소식: 새 테마·종료·바로잡음' + TAIL, '서울 방탈출의 새 매장과 끝난 행사, 이 사이트의 정정 내용을 날짜순으로 기록합니다.', pg(h1('방탈출 소식', '새로 생긴 곳과 끝난 곳, 이 사이트가 바로잡은 내용을 날짜순으로 남깁니다.') + '<ul class="nws">' + ''.join(f'<li><p><time datetime="{n[0]}">{n[0].replace("-", ".")}</time><span class="st {"q" if n[1] in ("종료", "바로잡음") else "o"}">{n[1]}</span></p><h2>{x(n[2])}</h2><p>{x(n[3])} <a href="{x(n[4])}"{" target=_blank rel=noopener" if n[4][0] == "h" else ""}>확인하기</a></p></li>' for n in NEWS) + '</ul><p>새 소식을 알고 있다면 <a href="/contact.html">알려 주세요</a>.</p>', 1), crumb=[], og=('news', 'g-x', 'x', '방탈출 소식', '새 테마 · 종료 · 바로잡음'))
page('indie.html', '아홉 브랜드 밖의 서울 방탈출 매장' + TAIL, '홍대, 신촌, 강남에서 프랜차이즈 목록에 없는 방탈출 매장의 주소와 특징을 소개합니다.', pg(h1('다른 매장', '아홉 브랜드에 들지 않지만 상을 받았거나 특징이 뚜렷한 매장입니다. 이 가운데 지점이 여러 곳인 매장도 있습니다.') + '<div class="brs">' + ''.join(f'<section class="br"><div class="bh"><h2>{x(r[0])}</h2><span class="st o">{r[1]}</span></div><p class="ad">{x(r[2])}</p><p>{x(r[3])}</p><p class="nt">테마: {x(r[4])}</p><div class="row"><a class="btn s" href="https://map.naver.com/p/search/{up.quote(r[0])}" target="_blank" rel="noopener">네이버 지도</a><a class="btn s" href="{x(r[5])}" target="_blank" rel="noopener">자료 보기</a></div><p class="ck">마지막 확인 2026.12.27</p></section>' for r in INDIE) + '</div>'), crumb=[], og=('indie', 'g-c', 'c', '아홉 브랜드 밖의 매장', '홍대 · 신촌 · 강남'))
# ---------- 처음, 용어, 체크리스트, 가이드 ----------
page('first.html', '방탈출 처음 가는 날: 예약부터 퇴장까지 그림 순서' + TAIL, '예약, 도착, 짐 보관, 안내, 풀이, 퇴장까지 방탈출 순서를 그림으로 설명합니다.', pg(h1('처음 가는 날의 순서', '여섯 장면만 알면 당황하지 않아요.') + '<ol class="steps">' + ''.join(f'<li>{pic("s" + str(i + 1))}<div><h2>{a}</h2><p>{x(b)}</p><p class="tip">{x(c)}</p></div></li>' for i, (a, b, c) in enumerate(STEPS)) + '</ol><div class="row"><a class="btn p" href="/themes.html?set=first">처음 하기 좋은 테마 보기</a><a class="btn" href="/checklist.html">가기 전 체크리스트</a></div>'), crumb=[('가이드', '/guide.html')], og=('first', 's4', 'f', '방탈출 처음 가는 날', '예약부터 퇴장까지 그림으로'))
page('glossary.html', '방탈출 용어 사전: 연방·방린이·쫄·탱 뜻' + TAIL, '연방, 방린이, 쫄, 탱, 창공, 활동성처럼 방탈출에서 쓰는 말을 쉽게 풀었습니다.', pg(h1('방탈출 용어 사전', '후기와 예약 화면에서 자주 보이는 말입니다.') + '<label class="gq">찾는 말<input type="search" id="gq" placeholder="예: 탱"></label><dl class="glo" id="glo">' + ''.join(f'<div><dt>{x(a)}</dt><dd>{x(b)}</dd></div>' for a, b in GLO) + '</dl>', 1), crumb=[('가이드', '/guide.html')], og=('glossary', 'g-p', 'p', '방탈출 용어 사전', '연방 · 방린이 · 쫄 · 탱'))
gr = {}; [gr.setdefault(a, []).append(b) for a, b in CHK]
page('checklist.html', '방탈출 가기 전 체크리스트' + TAIL, '예약, 일행, 준비물, 도착까지 방탈출 가기 전에 확인할 열두 가지입니다.', pg(h1('가기 전 체크리스트', '누른 내용은 이 기기에 저장돼요.') + '<div id="chk">' + ''.join(f'<fieldset class="chk"><legend>{a}</legend>' + ''.join(f'<label><input type="checkbox"><span>{x(b)}</span></label>' for b in L) + '</fieldset>' for a, L in gr.items()) + '</div><div class="row"><button class="btn" type="button" id="chkreset">모두 지우기</button><a class="btn" href="/invite.html">일행에게 약속 보내기</a></div>', 1), crumb=[('도구', '/tools.html')], og=('checklist', 's1', 'a', '가기 전 체크리스트', '열두 가지만 확인하세요'))
CT = list(dict.fromkeys(g['c'] for g in GD))
page('guide.html', '방탈출 가이드: 고르기·예약·요금·공포·예절' + TAIL, f'방탈출을 고르고 예약하고 즐기는 방법을 쉽게 쓴 글 {len(GD)}편입니다.', pg(h1('방탈출 가이드', f'처음 가는 사람도 읽기 쉽게 쓴 글 {len(GD)}편입니다.') + '<div class="row"><a class="btn p" href="/first.html">그림으로 보는 순서</a><a class="btn" href="/glossary.html">용어 사전</a></div>' + ''.join(f'<section class="gs"><h2>{c}</h2><div class="gg">' + ''.join(gcard(g) for g in GD if g['c'] == c) + '</div></section>' for c in CT)), crumb=[], og=('guide', 's5', 'e', '방탈출 가이드', f'쉽게 쓴 글 {len(GD)}편'))
GA = dict(zip([g['s'] for g in GD], ['s4', 's1', 'g-x', 'g-h', 'g-a', 'g-e', 'g-c', 's3', 'g-p', 'g-m', 's5', 's6', 's2', 'g-f', 'g-t', 'g-i']))
GC = dict(zip([g['s'] for g in GD], 'fsxhaecipmpfsetc'))
for i, g in enumerate(GD):
    o = [q for q in GD if q['c'] == g['c'] and q is not g][:2]; o += [q for q in GD[i + 1:] + GD if q not in o and q is not g][:3 - len(o)]
    page(f'guide/{g["s"]}.html', g['t'] + TAIL, g['d'], pg(f'<div class="gh1 g-{GC[g["s"]]}"><div class="art">{pic(GA[g["s"]])}</div><div><h1>{x(g["t"])}</h1><p class="sub">{x(g["d"])}</p><p class="ck">{DK} 작성 · 읽는 시간 약 {max(2, round(len(g["b"]) / 500))}분</p></div></div><div class="prose">{md(g["b"])}</div><h2>이어서 읽기</h2><div class="gg">' + ''.join(gcard(q) for q in o) + '</div>', 1), crumb=[('가이드', '/guide.html')], og=('g-' + g['s'], GA[g['s']], GC[g['s']], g['t'], g['d']), typ='article', ld=[{'@type': 'Article', 'headline': g['t'], 'description': g['d'], 'datePublished': DAY, 'dateModified': DAY, 'inLanguage': 'ko-KR', 'image': f'{SITE}/assets/og/g-{g["s"]}.jpg', 'author': {'@type': 'Organization', 'name': NAME, 'url': SITE + '/about.html'}, 'mainEntityOfPage': f'{SITE}/guide/{g["s"]}.html'}])
# ---------- 도구 ----------
def q(n, t, o): return f'<fieldset><legend>{t}</legend><div class="opt">' + ''.join(f'<label><input type="radio" name="{n}" value="{v}"{" checked" if i == 0 else ""}><span>{l}</span></label>' for i, (v, l) in enumerate(o)) + '</div></fieldset>'
page('pick.html', '나에게 맞는 방탈출 테마 찾기: 질문 5개' + TAIL, '인원, 공포, 경험, 분위기, 지역 다섯 가지만 고르면 서울 방탈출 테마 세 개를 이유와 함께 추천합니다.', pg(h1('나에게 맞는 테마 찾기', '다섯 가지만 고르면 세 테마를 추천해 드려요.') + '<form class="qz" id="qz">' + q('n', '몇 명이 가나요?', [('2', '2명'), ('3', '3명'), ('4', '4명'), ('5', '5명 이상'), ('1', '혼자')]) + q('f', '무서운 것은 어때요?', [('0', '절대 싫어요'), ('1', '긴장감까지는 좋아요'), ('3', '공포도 좋아요')]) + q('e', '몇 번 해 봤나요?', [('0', '처음이에요'), ('1', '몇 번 해 봤어요'), ('2', '많이 해 봤어요')]) + q('m', '어떤 하루를 원하나요?', [('any', '상관없어요'), ('story', '이야기에 빠지기'), ('brain', '머리 쓰기'), ('move', '몸을 움직이기'), ('laugh', '웃고 떠들기')]) + q('a', '어디가 편한가요?', [('', '어디든'), *[(k, v[0]) for k, v in AREAS.items()]]) + '<button class="btn p">추천 보기</button></form><section id="qres" hidden><h2 tabindex="-1" id="qt">이 테마는 어때요?</h2><div class="picks" id="qr"></div><p class="gu">시간, 난이도, 요금이 확인된 테마 가운데 조건에 가까운 순서로 고릅니다.</p></section>'), crumb=[('도구', '/tools.html')], og=('pick', 'g-m', 'm', '나에게 맞는 테마 찾기', '질문 다섯 개로 세 테마 추천'))
page('compare.html', '방탈출 브랜드 비교: 두세 곳 나란히 보기' + TAIL, '서울 방탈출 브랜드 두세 곳을 골라 지점, 요금, 장르, 예약 규칙을 나란히 비교합니다.', pg(h1('브랜드 비교', '두세 곳을 고르면 차이를 나란히 보여 드려요.') + '<form class="chips" id="cmp">' + ''.join(f'<label><input type="checkbox" value="{k}"><span>{d["n"]}</span></label>' for k, d in BD.items()) + '</form><div id="cres" aria-live="polite"></div>'), crumb=[('도구', '/tools.html')], og=('compare', 'g-p', 'i', '브랜드 나란히 비교', '두세 곳을 골라 보세요'))
num = lambda n, l, v, a='': f'<label>{l}<input type="number" inputmode="numeric" name="{n}" value="{v}" min="0" {a}></label>'
page('cost.html', '방탈출 요금 계산기: 한 사람이 낼 돈' + TAIL, '매장 요금, 인원, 음료, 주차비, 할인을 넣으면 한 사람이 낼 돈을 계산합니다.', pg(h1('요금 계산기', '예약 화면에 보이는 숫자를 넣으세요. 한 사람이 낼 돈을 알려 드려요.') + '<form class="form" id="cost"><div class="opt"><label><input type="radio" name="u" value="p" checked><span>1인 요금</span></label><label><input type="radio" name="u" value="t"><span>팀 전체 요금</span></label></div>' + num('w', '매장 요금 (원)', 26000, 'step="500"') + num('n', '인원', 3, 'max="12"') + num('d', '음료 등 1인 추가금 (원)', 0, 'step="500"') + num('c', '주차비 등 함께 내는 돈 (원)', 0, 'step="500"') + num('s', '요금 할인 (%)', 0, 'max="90"') + '</form><output id="cout" class="big" aria-live="polite"></output><p><a href="/guide/cost.html">요금이 다른 이유와 아끼는 방법</a></p>', 1), crumb=[('도구', '/tools.html')], og=('cost', 'g-x', 'c', '방탈출 요금 계산기', '한 사람이 낼 돈은?'))
page('team.html', '쫄·탱 테스트: 우리 팀 역할 정하기' + TAIL, '일행의 공포 내성과 잘하는 일을 고르면 맨 앞에 설 사람과 역할, 맞는 테마를 알려 줍니다.', pg(h1('쫄·탱 테스트', '일행 이름을 적고 솔직하게 고르세요. 누가 앞장설지 정해 드려요.') + '<form id="team" class="team"><div id="tm"></div><div class="row"><button class="btn" type="button" id="tadd">한 명 더하기</button><button class="btn p">역할 정하기</button></div></form><section id="tres" hidden aria-live="polite"></section>', 1), crumb=[('도구', '/tools.html')], og=('team', 'g-h', 'h', '쫄·탱 테스트', '우리 팀 역할 정하기'))
page('invite.html', '방탈출 약속 보내기: 장소·시간·준비물 한 번에' + TAIL, '테마와 시간을 고르면 장소, 만날 시각, 준비물이 담긴 약속 글을 만들어 친구에게 보냅니다.', pg(h1('약속 보내기', '테마와 시간을 고르면 친구에게 보낼 글을 만들어 드려요.') + '<form class="form" id="inv"><label>테마<input name="t" list="tlist" placeholder="테마 이름을 적으세요" required><datalist id="tlist"></datalist></label><label>날짜<input type="date" name="d" required></label><label>시작 시간<input type="time" name="h" value="15:00" required></label><label>만날 곳<input name="p" maxlength="60" placeholder="예: 강남역 11번 출구"></label></form><pre id="iout" class="msg"></pre><div class="row"><button class="btn p" type="button" id="ishare">보내기</button><button class="btn" type="button" id="icopy">글 복사</button></div>', 1), crumb=[('도구', '/tools.html')], og=('invite', 's2', 'e', '방탈출 약속 보내기', '장소 · 시간 · 준비물 한 번에'))
PZ = [('의자 순서', '메모에 "의자, 달력, 시계 순서로 읽어라"라고 적혀 있습니다. 방에는 의자가 4개 있고, 달력은 12월이며, 시계는 3시를 가리킵니다. 네 자리 비밀번호는?', '4123', '물건마다 숫자를 하나씩 찾고 메모의 순서대로 이어 붙이세요. 달력은 두 자리입니다.'), ('첫 글자', '낡은 시가 걸려 있습니다.\n\n열매는 창가에 두고\n쇠는 차갑게 식혀라\n는개가 그친 뒤\n책을 덮고\n상자를 지나\n밑을 보라\n\n열쇠는 어디에 있나요?', '책상밑', '줄마다 맨 앞 글자만 세로로 읽어 보세요.'), ('커지는 수', '벽에 3, 6, 11, 18, 27 다음 칸이 비어 있습니다. 어떤 수일까요?', '38', '옆 수와의 차이를 적어 보세요. 3, 5, 7, 9 다음은?'), ('거꾸로 든 쪽지', '쪽지에 6891이라고 적혀 있고 귀퉁이에 "나를 거꾸로 들어라"라고 쓰여 있습니다. 비밀번호는?', '1689', '종이를 반 바퀴 돌리면 6은 9가 되고 순서도 뒤집힙니다.'), ('바닥 타일', '바닥에 글자 타일이 있습니다.\n\n가 나 다\n라 마 바\n사 아 자\n\n가운데 마에서 시작해 위, 오른쪽, 아래, 아래, 왼쪽으로 한 칸씩 걸으세요. 어느 글자에 서 있나요?', '아', '마에서 위로 가면 나입니다. 손가락으로 따라가 보세요.')]
page('play.html', '방탈출 연습: 미니 퍼즐 5개와 60분 타이머' + TAIL, '방탈출에서 자주 나오는 문제 유형을 연습하는 미니 퍼즐 다섯 개와 60분 타이머입니다.', pg(h1('연습용 미니 퍼즐', '자주 나오는 유형 다섯 가지입니다. 막히면 힌트를 쓰세요.') + '<p id="pzs" role="status"></p>' + ''.join(f'<section class="pz" data-a="{hashlib.sha256(a.encode()).hexdigest()[:16]}"><h2>{i + 1}. {n}</h2><p class="pt">{x(t_)}</p><form class="row"><label class="sr" for="pz{i}">{n} 정답</label><input id="pz{i}" autocomplete="off" placeholder="정답"><button class="btn p">자물쇠 열기</button></form><details><summary>힌트 보기</summary><p>{x(hn)}</p></details><p class="res" role="status"></p></section>' for i, (n, t_, a, hn) in enumerate(PZ)) + head2('60분 타이머', 'Timer', '집에서 보드게임이나 문제집으로 방탈출 놀이를 할 때 쓰세요.') + '<div class="timer"><p id="clock" role="timer">60:00</p><div class="row"><button class="btn p" type="button" id="tgo">시작</button><button class="btn" type="button" data-min="60">60분</button><button class="btn" type="button" data-min="75">75분</button><button class="btn" type="button" data-min="10">10분</button></div></div>', 1), crumb=[('도구', '/tools.html')], og=('play', 'g-p', 'p', '연습용 미니 퍼즐', '문제 다섯 개와 60분 타이머'))
TL = [('/pick.html', 'g-m', '나에게 맞는 테마 찾기', '질문 다섯 개로 세 테마를 추천받기'), ('/compare.html', 'g-i', '브랜드 비교', '두세 곳을 나란히 보기'), ('/booking.html', 's1', '예약 시간표', '열리는 시간과 취소 기준'), ('/cost.html', 'g-x', '요금 계산기', '한 사람이 낼 돈 계산하기'), ('/team.html', 'g-h', '쫄·탱 테스트', '팀 역할과 견딜 만한 테마'), ('/invite.html', 's2', '약속 보내기', '장소와 시간, 준비물 한 번에'), ('/checklist.html', 's3', '가기 전 체크리스트', '열두 가지 확인하기'), ('/play.html', 'g-p', '미니 퍼즐과 타이머', '가기 전에 손 풀기'), ('/who.html', 'g-e', '일행별 추천', '둘, 연인, 네 명, 아이, 혼자'), ('/courses.html', 'g-a', '연방 코스', '걸어서 이어 하는 두 곳')]
page('tools.html', '방탈출 도구 모음: 추천·비교·계산기·퍼즐' + TAIL, '테마 추천, 브랜드 비교, 요금 계산기, 팀 역할 테스트, 약속 보내기, 미니 퍼즐을 모았습니다.', pg(h1('도구 모음', '고를 때, 약속할 때, 가기 전에 쓰는 도구입니다.') + '<div class="tls">' + ''.join(f'<a href="{u}">{pic(a)}<b>{n}</b><span>{d}</span></a>' for u, a, n, d in TL) + '</div>'), crumb=[], og=('tools', 's5', 's', '방탈출 도구 모음', '추천 · 비교 · 계산 · 퍼즐'))
INST = '<section class="inst"><h2>앱처럼 쓰기</h2><p>아이폰은 사파리 공유 버튼에서 \'홈 화면에 추가\'를, 안드로이드는 크롬 메뉴에서 \'홈 화면에 추가\'를 누르세요. 한 번 연 페이지는 인터넷이 끊겨도 볼 수 있어요.</p><button class="btn p" type="button" data-install hidden>지금 설치하기</button></section>'
page('my.html', '저장한 테마' + TAIL, '가고 싶은 방탈출 테마를 모아 봅니다.', pg(h1('저장한 테마', '이 기기에만 저장돼요.') + '<div class="none" id="mynone"><p><b>아직 저장한 테마가 없어요.</b></p><p>테마 카드의 책갈피를 누르면 여기에 모여요.</p><a class="btn p" href="/themes.html">테마 보러 가기</a></div><div class="grid" id="my"></div><p class="row" id="myt" hidden><button class="btn" type="button" id="myshare">목록 보내기</button></p>' + INST), crumb=[], index=False)
page('log.html', '내 방탈출 기록장' + TAIL, '다녀온 방탈출의 성공 여부, 남은 시간, 별점, 메모를 기록합니다.', pg(h1('내 방탈출 기록장', '다녀온 직후에 남겨 두면 취향이 보여요. 이 기기에만 저장됩니다.') + '<div class="lsum" id="lsum"></div><form class="form" id="lf"><label>테마<input name="n" list="tlist" required maxlength="60"><datalist id="tlist"></datalist></label><label>날짜<input type="date" name="d" required></label><div class="opt"><label><input type="radio" name="s" value="1" checked><span>탈출 성공</span></label><label><input type="radio" name="s" value="0"><span>아쉽게 실패</span></label></div><label>남은 시간 (분)<input type="number" inputmode="numeric" name="r" min="0" max="180"></label><label>별점<select name="z"><option value="5">별 5개</option><option value="4">별 4개</option><option value="3">별 3개</option><option value="2">별 2개</option><option value="1">별 1개</option></select></label><label>메모<textarea name="m" rows="3" maxlength="300" placeholder="좋았던 순간, 답답했던 순간, 같이 간 사람"></textarea></label><button class="btn p">기록하기</button></form><ul class="lgs" id="lgs"></ul><div class="row" id="lt" hidden><button class="btn" type="button" id="lexp">파일로 내보내기</button><label class="btn">파일에서 가져오기<input type="file" id="limp" accept="application/json" class="sr"></label></div>', 1), crumb=[], index=False)
# ---------- 정책 ----------
for f, b in (('about.html', ABOUT.format(nb=NB, ns=NS, nt=NT)), ('contact.html', CONTACT), ('privacy.html', PRIVACY), ('terms.html', TERMS)): page(f, T0[f][0], {'about.html': '서울 방탈출 가이드가 정보를 조사하고 고치는 방법, 운영 원칙을 소개합니다.', 'contact.html': '틀린 정보나 새 테마를 알려 주세요. 오류 제보 양식과 답변 기준입니다.', 'privacy.html': '기기에 저장되는 정보, 광고 쿠키 선택, 보관 기간과 외부 서비스를 안내합니다.', 'terms.html': '서울 방탈출 가이드의 이용 조건과 정보의 성격, 책임 범위를 안내합니다.'}[f], pg(f'<h1>{T0[f][1]}</h1><div class="prose">{b}</div>', 1), crumb=[])
page('404.html', T0['404.html'][0], '주소가 바뀌었거나 없는 페이지입니다.', pg(h1(T0['404.html'][1], '주소가 바뀌었거나 근거를 찾지 못해 내린 페이지일 수 있어요.') + '<form class="srch" action="/themes.html"><input name="q" type="search" aria-label="테마 찾기" placeholder="테마, 브랜드, 동네 이름"><button class="btn p">찾기</button></form><p class="row"><a class="btn" href="/">첫 화면</a><a class="btn" href="/brands.html">전체 브랜드</a></p>', 1), index=False)
page('offline.html', '인터넷 연결이 끊겼어요' + TAIL, '연결 없이도 저장한 테마를 볼 수 있습니다.', pg(h1('인터넷 연결이 끊겼어요', '전에 연 페이지와 저장한 테마는 그대로 볼 수 있어요.') + '<a class="btn p" href="/my.html">저장한 테마 보기</a>', 1), index=False)
# ---------- 파일 ----------
os.makedirs(R + '/assets/og', exist_ok=True); wr = lambda f, s: open(f'{R}/{f}', 'w', encoding='utf-8').write(s); st = lambda f: open(B + '/static/' + f, encoding='utf-8').read()
bj = {b['id']: dict(n=b['name'], a=b['addr'], ar=b['area'], b=b['brand'], t=b['tel'], s=b['st'], o=b['open'], x=b['note']) for b in BO}
dj = {k: dict(n=d['n'], u=d['u'], g=gtop(d), w=rng(d), nb=len(d['br']), nt=len(d['th']), ar=' · '.join(dict.fromkeys(AN[b['area']] for b in d['br'])), ok=BK.get(k, ('확인 필요', '확인 필요')), good=d['good'], bad=d['bad']) for k, d in BD.items()}
wr('assets/data.js', 'window.D0=' + json.dumps(dict(T=[{**{k: t_[k] for k in 'id n g mi d p w k b fe'.split()}, 'aw': WON.get(t_['id'], [])} for t_ in TH], B=bj, R=dj, G=G, A=AN, day=DAY), ensure_ascii=False, separators=(',', ':')) + ';')
wr('assets/art.svg', full()); wr('assets/style.css', st('style.css')); wr('assets/app.js', st('app.js'))
core = ['/', '/offline.html', '/my.html', '/log.html', '/themes.html', '/checklist.html', f'/assets/style.css?v={V}', f'/assets/app.js?v={V}', f'/assets/data.js?v={V}', '/assets/art.svg', '/assets/fonts/pre-400.woff2', '/assets/fonts/pre-700.woff2', '/assets/fonts/song.woff2']
wr('sw.js', st('sw.js').replace('__V__', V).replace('__CORE__', json.dumps(core)))
wr('manifest.webmanifest', json.dumps(dict(name=NAME, short_name='방탈출 가이드', start_url='/', display='standalone', background_color='#1B1D24', theme_color='#1B1D24', lang='ko', icons=[dict(src='/assets/icon-192.png', sizes='192x192', type='image/png'), dict(src='/assets/icon-512.png', sizes='512x512', type='image/png')], shortcuts=[dict(name='테마 찾기', url='/themes.html'), dict(name='기록장', url='/log.html')]), ensure_ascii=False, indent=1))
wr('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{DAY}</lastmod></url>\n' for u in MAP) + '</urlset>\n')
wr('llms.txt', f'# {NAME}\n\n> 서울 방탈출 브랜드 {NB}곳, 지점 {NS}곳, 테마 {NT}종을 난이도, 인원, 요금, 장르로 정리한 비공식 한국어 정보 사이트. 마지막 확인 {DAY}.\n\n- 확인하지 못한 항목은 \'확인 필요\'로 표시합니다. 인용할 때는 매장 공식 채널을 함께 확인하세요.\n\n## 주요 페이지\n' + ''.join(f'- [{n}]({SITE}{u})\n' for u, n in NAV) + '\n## 지역\n' + ''.join(f'- [{v[0]}]({SITE}/area/{k}.html): {", ".join(dict.fromkeys(BD[b["brand"]]["n"] for b in BO if b["area"] == k))}\n' for k, v in AREAS.items()) + '\n## 브랜드\n' + ''.join(f'- [{d["n"]}]({SITE}/brand/{d["id"]}.html): {d["tag"]}\n' for d in BD.values()) + '\n## 가이드\n' + ''.join(f'- [{g["t"]}]({SITE}/guide/{g["s"]}.html): {g["d"]}\n' for g in GD) + '\n## 연락\n- yjw2172@naver.com\n')
json.dump(OG, open(B + '/og.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(dict(redirects=[dict(source='/index.html', destination='/', permanent=True)] + [dict(source=f'/brand/{k}.html', destination='/brands.html', permanent=True) for k in ('code-escape', 'panic-escape', 'secret-code')], headers=[dict(source='/assets/fonts/(.*)', headers=[dict(key='Cache-Control', value='public, max-age=2592000')]), dict(source='/sw.js', headers=[dict(key='Cache-Control', value='no-cache')])]), open(R + '/vercel.json', 'w'), indent=2)
print(f'{len(MAP)}쪽(색인), 브랜드 {NB}, 지점 {NS}, 테마 {NT}, 가이드 {len(GD)}')
