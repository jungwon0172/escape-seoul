#!/usr/bin/env python3
"""페이지에 쓰인 글자만 남긴 글꼴 만들기.
사용법: python3 build/fonts.py <Pretendard woff2 폴더> <@fontsource/song-myung/files 폴더>
필요: pip install fonttools brotli. 없는 글자는 기기 글꼴로 보인다."""
import glob, os, sys, tempfile
from fontTools import subset
from fontTools.merge import Merger
from fontTools.ttLib import TTFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); pre, song = sys.argv[1:3]
pages = glob.glob(R + '/*.html') + glob.glob(R + '/*/*.html') + glob.glob(R + '/assets/*.js') + [R + '/build/og.json']
chars = {ord(c) for f in pages for c in open(f, encoding='utf-8').read()} | set(range(32, 127))

def cut(font, keep, layout=True):
    o = subset.Options(); o.flavor = None; o.notdef_outline = True
    if not layout: o.drop_tables += ['GSUB', 'GPOS', 'GDEF', 'vhea', 'vmtx', 'VORG']; o.hinting = False
    s = subset.Subsetter(o); s.populate(unicodes=keep); s.subset(font); return font

def save(font, name):
    p = '%s/assets/fonts/%s.woff2' % (R, name); font.flavor = 'woff2'; font.save(p); print(name, os.path.getsize(p) // 1024, 'KB')

os.makedirs(R + '/assets/fonts', exist_ok=True)
for src, out in (('Pretendard-Regular', 'pre-400'), ('Pretendard-Bold', 'pre-700')): save(cut(TTFont('%s/%s.woff2' % (pre, src)), chars), out)
tmp = tempfile.mkdtemp(); parts = []; left = set(chars)
for f in sorted(glob.glob(song + '/song-myung-*-400-normal*.woff2')):   # 여러 조각으로 나뉜 글꼴을 하나로 합친다
    font = TTFont(f); have = left & set(font.getBestCmap())
    if not have: continue
    left -= have; p = '%s/%d.ttf' % (tmp, len(parts)); cut(font, have, False); font.flavor = None; font.save(p); parts.append(p)
save(Merger().merge(parts), 'song')
