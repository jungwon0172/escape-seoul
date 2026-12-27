/* 공유 이미지와 아이콘: node build/og.js [all]. build.py 다음에 실행. 기본은 없는 것만 만든다. playwright 필요 */
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const root = path.dirname(__dirname), out = root + '/assets/og', all = process.argv[2] === 'all';
const L = JSON.parse(fs.readFileSync(__dirname + '/og.json', 'utf8')).filter(x => all || !fs.existsSync(`${out}/${x.id}.jpg`));
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const face = [['pre-400', 'Pre', 400], ['pre-700', 'Pre', 700], ['song', 'Song', 400]].map(([f, n, w]) => `@font-face{font-family:${n};font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(`${root}/assets/fonts/${f}.woff2`).toString('base64')})}`).join('');
const css = fs.readFileSync(__dirname + '/static/style.css', 'utf8').replace(/@font-face\{[^}]*\}/g, '') + face +
  `body{width:1200px;height:630px;overflow:hidden;background:#1b1d24}.o{position:relative;width:1200px;height:630px}.o .tb0{position:absolute;left:50px;top:42px;height:66px;padding:15px 70px 0 34px;background:#c9ab6a;color:#2a2418;font:400 28px Song;clip-path:polygon(0 100%,0 10px,10px 0,calc(100% - 46px) 0,100% 100%)}
  .o .bd{position:absolute;left:50px;top:100px;width:1100px;height:480px;background:#dfc48a;color:#2a2418;border-radius:0 12px 12px 12px;display:grid;grid-template-columns:1fr 360px;overflow:hidden}.o .tx{padding:50px 34px 40px 50px;display:flex;flex-direction:column;justify-content:center}.o h1{font-size:66px;line-height:1.25;margin:0 0 22px}.o p{font-size:29px;line-height:1.5;margin:0}.o .ph{background:var(--c1);display:flex;align-items:center;justify-content:center}.o .ph .pic{width:270px;height:270px;--c1:inherit;--c2:inherit}`;
const icon = (s, pad) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="${s}" height="${s}" style="display:block"><rect width="64" height="64" fill="#1b1d24"/><g transform="translate(32 32) scale(${pad}) translate(-32 -32)"><path d="M21 29v-7a11 11 0 0 1 22 0v7" fill="none" stroke="#dcb75c" stroke-width="5"/><rect x="14" y="28" width="36" height="27" rx="4" fill="#dcb75c"/><circle cx="32" cy="39" r="4.500" fill="#1b1d24"/><path d="M30 40h4l1.500 9h-7z" fill="#1b1d24"/></g></svg>`;
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(), sprite = fs.readFileSync(root + '/assets/art.svg', 'utf8').replace('<svg ', '<svg style="position:absolute;width:0;height:0" '); let n = 0;
  await Promise.all([0, 1, 2].map(async () => {
    const p = await b.newPage({ viewport: { width: 1200, height: 630 } }); await p.setContent(`<style>${css}</style>${sprite}<div id="z"></div>`);
    for (let x; (x = L.shift());) {
      await p.evaluate(async h => { document.getElementById('z').innerHTML = h; await document.fonts.ready; }, `<div class="o g-${x.g}"><div class="tb0">서울 방탈출 가이드</div><div class="bd"><div class="tx"><h1 style="${x.t.length > 20 ? 'font-size:52px' : ''}">${esc(x.t)}</h1><p>${esc(x.s)}</p></div><div class="ph"><svg class="pic"><use href="#${x.a}"/></svg></div></div></div>`);
      await p.screenshot({ path: `${out}/${x.id}.jpg`, type: 'jpeg', quality: 80 }); n++;
    }
  }));
  for (const s of [192, 512]) { const f = `${root}/assets/icon-${s}.png`; if (!all && fs.existsSync(f)) continue; const p = await b.newPage({ viewport: { width: s, height: s } }); await p.setContent(`<style>body{margin:0}</style>${icon(s, .85)}`); await p.screenshot({ path: f }); await p.close(); }
  await b.close(); console.log('공유 이미지', n);
})();
