(function () {
  'use strict';
  var D = document, X = window.D0, T = X.T, B = X.B, R = X.R, G = X.G, BY = {}, LS = {
    get: function (k, d) { try { var v = localStorage.getItem('esc.' + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem('esc.' + k, JSON.stringify(v)); return true; } catch (e) { return false; } }
  };
  T.forEach(function (t) { BY[t.id] = t; });
  function $(s, r) { return (r || D).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || D).querySelectorAll(s)); }
  function on(e, n, f) { if (e) e.addEventListener(n, f); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function won(n) { return Math.round(n).toLocaleString('ko-KR') + '원'; }
  function today() { return new Date(Date.now() + 324e5).toISOString().slice(0, 10); }
  function toast(t) { var o = $('.toast'); if (o) o.remove(); o = D.createElement('div'); o.className = 'toast'; o.setAttribute('role', 'status'); o.textContent = t; ($('dialog[open]') || D.body).appendChild(o); setTimeout(function () { o.remove(); }, 2600); }
  function copy(s, m) { function no() { var a = D.createElement('textarea'); a.value = s; ($('dialog[open]') || D.body).appendChild(a); a.select(); var ok = D.execCommand('copy'); a.remove(); toast(ok ? m : '복사하지 못했어요. 글을 길게 눌러 복사하세요'); } if (navigator.clipboard) navigator.clipboard.writeText(s).then(function () { toast(m); }, no); else no(); }
  function share(s, u) { if (navigator.share) navigator.share(u ? { text: s, url: u } : { text: s }).catch(function () {}); else copy(s + (u ? '\n' + u : ''), '복사했어요. 대화방에 붙여 넣으세요'); }
  function ppl(p) { return !p[0] ? '' : !p[1] ? p[0] + '명 이상' : p[0] === p[1] ? p[0] + '명' : p[0] + '~' + p[1] + '명'; }
  function gen(t) { return t.g.map(function (k) { return G[k]; }).join('·'); }
  function pic(n) { return '<svg class="pic" aria-hidden="true"><use href="/assets/art.svg#' + n + '"/></svg>'; }
  function ic(n) { return '<svg class="i" aria-hidden="true"><use href="/assets/art.svg#i-' + n + '"/></svg>'; }

  /* 광고 쿠키: 허용을 누르기 전에는 광고 코드를 부르지 않는다 */
  var ck = $('#ck'), choice = LS.get('ads', null), hn = location.hostname;
  if (choice === 'yes' && hn !== 'localhost' && !(/\.vercel\.app$/.test(hn) && hn !== 'escape-seoul.vercel.app')) ads();
  function ads() { if ($('#gads')) return; var s = D.createElement('script'); s.id = 'gads'; s.async = true; s.crossOrigin = 'anonymous'; s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2557338953436433'; D.head.appendChild(s); }
  if (ck && !choice) ck.hidden = false;
  $$('[data-ck]').forEach(function (b) { on(b, 'click', function () { var had = LS.get('ads', null); LS.set('ads', b.dataset.ck); ck.hidden = true; if (b.dataset.ck === 'yes' || had === 'yes') location.reload(); }); });
  $$('[data-ckopen]').forEach(function (b) { on(b, 'click', function () { ck.hidden = false; $('button', ck).focus(); }); });

  on($('[data-theme-btn]'), 'click', function () { var r = D.documentElement, l = r.dataset.theme === 'light'; if (l) delete r.dataset.theme; else r.dataset.theme = 'light'; LS.set('theme', l ? 'dark' : 'light'); toast(l ? '어두운 화면' : '밝은 화면'); });
  on($('[data-big-btn]'), 'click', function () { var r = D.documentElement, b = r.hasAttribute('data-big'); if (b) r.removeAttribute('data-big'); else r.setAttribute('data-big', ''); LS.set('big', !b); toast(b ? '글자를 기본 크기로 바꿨어요' : '글자를 크게 바꿨어요'); });

  /* 저장 */
  function saved() { return LS.get('saved', []); }
  function paint() { var s = saved(); $$('[data-save]').forEach(function (b) { var y = s.indexOf(b.dataset.save) >= 0; b.setAttribute('aria-pressed', y); var l = $('span', b); if (l) l.textContent = y ? '저장했어요' : '저장하기'; }); }
  on(D, 'click', function (e) {
    var b = e.target.closest('[data-save]'), o = e.target.closest('[data-open]'), c = e.target.closest('[data-copy]');
    if (b) { var s = saved(), i = s.indexOf(b.dataset.save); if (i >= 0) s.splice(i, 1); else s.push(b.dataset.save); toast(!LS.set('saved', s) ? '이 브라우저에서는 저장할 수 없어요' : i >= 0 ? '저장을 풀었어요' : '저장했어요. 저장 메뉴에서 볼 수 있어요'); paint(); my(); }
    else if (o) open(o.dataset.open); else if (c) copy(c.dataset.copy, '주소를 복사했어요');
  });

  /* 테마 자세히 */
  function links(b) {
    var a = (b.a || b.n).replace(/ (지하 ?\d*층?|\d+(·\d+)?층|\d+호|별관|코스모스).*$/, ''), q = encodeURIComponent(a);
    return '<a class="btn s" href="https://map.naver.com/p/search/' + q + '" target="_blank" rel="noopener">네이버 지도</a>' + (b.a ? '<a class="btn s" href="https://map.kakao.com/?q=' + q + '" target="_blank" rel="noopener">카카오맵 길찾기</a><button class="btn s" type="button" data-copy="' + esc(b.a) + '">주소 복사</button>' : '');
  }
  var dg;
  function open(id) {
    var t = BY[id]; if (!t) return; var b = B[t.b], r = R[b.b];
    if (!dg) { dg = D.createElement('dialog'); D.body.appendChild(dg); on(dg, 'click', function (e) { if (e.target === dg || e.target.closest('.dx')) dg.close(); }); on(dg, 'close', function () { if (/^#t-/.test(location.hash)) history.replaceState(null, '', location.pathname + location.search); }); }
    function rw(k, v) { return '<dt>' + k + '</dt><dd>' + (v || '확인 필요') + '</dd>'; }
    var fe = t.fe < 0 ? '장르를 확인하지 못했어요. 예약 전에 매장에 물어보세요' : t.fe === 0 ? '공포 장르 아님' : t.fe === 1 ? '긴장감이 있는 장르' : '공포 장르';
    dg.className = 'g-' + t.g[0]; dg.setAttribute('aria-label', t.n);
    dg.innerHTML = '<div class="dh">' + pic('g-' + t.g[0]) + '</div><button class="dx" type="button" aria-label="닫기">×</button><div class="dl"><h2>' + esc(t.n) + '</h2><p class="wh">' + esc(b.n) + (b.s === 'q' ? ' <span class="st q">운영 확인 필요</span>' : '') + '</p>' + (t.k ? '<p>' + esc(t.k) + '</p>' : '') +
      '<dl>' + rw('장르', gen(t)) + rw('시간', t.mi && t.mi + '분') + rw('난이도', t.d && t.d + ' / 5') + rw('공포', fe) + rw('인원', ppl(t.p)) + rw('1인 요금', t.w && won(t.w)) + rw('주소', esc(b.a)) + (b.o ? rw('예약 열리는 때', esc(b.o)) : '') + (t.aw.length ? rw('수상', esc(t.aw.join(', '))) : '') + rw('마지막 확인', X.day.replace(/-/g, '.')) + '</dl>' + (b.x ? '<p class="nt">' + esc(b.x) + '</p>' : '') +
      '<div class="row">' + links(b) + '</div><div class="row"><a class="btn p" href="' + r.u + '" target="_blank" rel="noopener">공식 사이트에서 예약</a><button class="btn" type="button" data-save="' + t.id + '"><span>저장하기</span></button><a class="btn" href="/invite.html?t=' + t.id + '">약속 보내기</a></div><p class="ck">활동성과 갑툭튀 여부는 매장마다 다르게 안내해요. 걱정되면 예약 전에 물어보세요. 자료와 규칙은 <a href="/brand/' + b.b + '.html#' + t.b + '">' + esc(r.n) + ' 페이지</a>에 있어요.</p></div>';
    paint(); if (!dg.open) dg.showModal(); dg.scrollTop = 0;
  }
  function hash() { var m = location.hash.match(/^#t-(.+)$/); if (m) open(m[1]); } on(window, 'hashchange', hash);

  function card(t) {
    var b = B[t.b], z = [t.mi && t.mi + '분', ppl(t.p), t.w && won(t.w)].filter(Boolean).join(' · ') || '시간·요금 확인 필요', l = '', i;
    if (t.d) { l = '<span class="lv"><span class="sr">난이도 ' + t.d + '</span>'; for (i = 1; i < 6; i++) l += '<i class="' + (i <= t.d ? 'on' : i - .5 <= t.d ? 'hf' : '') + '">' + ic('lock') + '</i>'; l += '</span>'; } else l = '<span class="un">난이도 확인 필요</span>';
    l += t.fe < 0 ? '<span class="un">공포 여부 확인 필요</span>' : t.fe === 0 ? '<span class="nof">공포 장르 아님</span>' : '<span class="gh"><span class="sr">공포 표시 ' + t.fe + ' / 3</span>' + [1, 2, 3].map(function (n) { return '<i class="' + (n <= t.fe ? 'on' : '') + '">' + ic('ghost') + '</i>'; }).join('') + '</span>';
    return '<article class="tc g-' + t.g[0] + '"><div class="art">' + pic('g-' + t.g[0]) + '<span class="gn">' + gen(t) + '</span></div><div class="tb"><h3><button type="button" data-open="' + t.id + '">' + esc(t.n) + '</button></h3><p class="wh">' + esc(b.n) + '</p>' + (t.aw.length ? '<p class="aw">' + esc(t.aw[0]) + '</p>' : '') + '<p class="fa">' + z + '</p><p class="mt">' + l + '</p></div><button class="sv" type="button" data-save="' + t.id + '" aria-label="' + esc(t.n) + ' 저장">' + ic('save') + '</button></article>';
  }
  function fits(t, n) { return t.p[0] && t.p[0] <= n && (!t.p[1] || t.p[1] >= n); }
  function norm(s) { return s.toLowerCase().replace(/[\s:.,·\-_!?]/g, ''); }

  /* 테마 찾기 */
  var F = $('#flt');
  if (F) {
    var L = $('#list'), cs = {}, ps = new URLSearchParams(location.search), order = [];
    $$('.tc', L).forEach(function (c) { cs[c.dataset.t] = c; order.push(c.dataset.t); });
    var set = ps.get('set'), E = F.elements;
    if (set === 'first') { E.d.value = '3'; E.f.checked = true; } if (set === 'calm') E.f.checked = true; if (set === 'two') E.n.value = '2';
    ['q', 'a', 'g', 'n', 'd', 'w', 'm', 'b', 'o'].forEach(function (k) { if (ps.has(k)) E[k].value = ps.get(k); }); if (ps.get('f')) E.f.checked = true; if (ps.get('aw')) E.aw.checked = true;
    var run = function (init) {
      var v = {}; ['q', 'a', 'g', 'n', 'd', 'w', 'm', 'b', 'o'].forEach(function (k) { v[k] = E[k].value; }); var q = norm(v.q), n = 0, ids = order.slice();
      if (v.o) ids.sort(function (x, y) { var s = BY[x], t = BY[y]; if (v.o === 'n') return s.n.localeCompare(t.n, 'ko'); return (s[v.o] || 1e9) - (t[v.o] || 1e9); });
      ids.forEach(function (id) {
        var t = BY[id], b = B[t.b], ok = (!q || norm(t.n + b.n + R[b.b].n + X.A[b.ar] + gen(t)).indexOf(q) >= 0) && (!v.a || b.ar === v.a) && (!v.b || b.b === v.b) && (!v.g || t.g.indexOf(v.g) >= 0) && (!v.n || fits(t, +v.n)) &&
          (!v.d || (t.d && (v.d === '5' ? t.d >= 4 : t.d <= +v.d))) && (!v.w || (t.w && t.w <= +v.w)) && (!v.m || (t.mi && (v.m === '76' ? t.mi > 75 : t.mi <= +v.m))) && (!E.f.checked || t.fe === 0) && (!E.aw.checked || t.aw.length);
        cs[id].hidden = !ok; if (ok) n++; if (v.o || !init) L.appendChild(cs[id]);
      });
      $('#cnt').textContent = n + '개 테마'; $('#none').hidden = n > 0;
      if (!init) { var u = new URLSearchParams(); Object.keys(v).forEach(function (k) { if (v[k]) u.set(k, v[k]); }); if (E.f.checked) u.set('f', 1); if (E.aw.checked) u.set('aw', 1); history.replaceState(null, '', location.pathname + (u.toString() ? '?' + u : '')); }
    };
    on(F, 'input', function () { run(); }); on(F, 'reset', function () { setTimeout(run, 0); }); on(F, 'submit', function (e) { e.preventDefault(); L.scrollIntoView(); }); run(true);
  }

  /* 다섯 질문 추천 */
  var Q = $('#qz');
  on(Q, 'submit', function (e) {
    e.preventDefault(); var v = {}; $$(':checked', Q).forEach(function (i) { v[i.name] = i.value; }); var n = +v.n, M = { story: 'emf', brain: 'mp', move: 'ai', laugh: 'c' };
    var L = T.filter(function (t) { return B[t.b].s === 'o' && t.mi && t.w && t.fe >= 0 && fits(t, n) && t.fe <= +v.f && (!v.a || B[t.b].ar === v.a); }).map(function (t) {
      var s = t.aw.length ? 1.5 : 0, w = [ppl(t.p) + ' 예약을 받아요']; var d = t.d || 3;
      if (v.e === '0') { s -= Math.max(0, d - 3) * 3 + Math.max(0, t.mi - 75) / 10; if (d <= 3) { s += 2; w.push(t.d ? '난이도 ' + t.d + '이라 처음에도 무리가 적어요' : '난이도는 매장에 물어보세요'); } } else if (v.e === '2') { if (d >= 4) { s += 3; w.push('난이도 ' + t.d + '로 도전할 만해요'); } } else if (d >= 3 && d <= 4) s += 1;
      if (v.f === '3' && t.fe === 3) { s += 3; w.push('공포 장르예요'); } if (v.f === '0') w.push('공포 장르가 아니에요');
      if (M[v.m]) { if (t.g.some(function (g) { return M[v.m].indexOf(g) >= 0; })) { s += 4; w.push(gen(t) + ' 장르라 원하는 분위기에 가까워요'); } } if (t.aw.length) w.push(t.aw[0] + ' 수상작이에요');
      return { t: t, s: s, w: w };
    }).sort(function (a, b) { return b.s - a.s || a.t.w - b.t.w; }), seen = {}, out = [];
    L.forEach(function (o) { var k = B[o.t.b].b; if (out.length < 3 && !seen[k]) { seen[k] = 1; out.push(o); } }); L.forEach(function (o) { if (out.length < 3 && out.indexOf(o) < 0) out.push(o); });
    $('#qr').innerHTML = out.length ? out.map(function (o) { return '<div>' + card(o.t) + '<p>' + esc(o.w.join('. ')) + '.</p></div>'; }).join('') : '<p>이 조건에 맞는 테마를 찾지 못했어요. 지역을 \'어디든\'으로 바꾸거나 인원을 나눠 보세요.</p>'; $('#qres').hidden = false; paint(); $('#qt').focus();
  });

  /* 비교 */
  var C = $('#cmp');
  if (C) {
    var pre = new URLSearchParams(location.search).get('b') || 'room-escape,key-escape', cb = $$('input', C); cb.forEach(function (c) { c.checked = pre.split(',').indexOf(c.value) >= 0; });
    var cmp = function (e) {
      var s = cb.filter(function (c) { return c.checked; }); if (s.length > 3) { e.target.checked = false; toast('세 곳까지만 고를 수 있어요'); return cmp(); }
      s = s.map(function (c) { return c.value; }); if (e) history.replaceState(null, '', '?b=' + s.join(','));
      if (s.length < 2) { $('#cres').innerHTML = '<p class="none">비교할 브랜드를 두 곳 이상 고르세요.</p>'; return; }
      var K = [['지역', 'ar'], ['지점', 'nb', '곳'], ['테마', 'nt', '종'], ['1인 요금', 'w'], ['많은 장르', 'g'], ['예약 열리는 때', 'ok', 0], ['취소·환불', 'ok', 1], ['맞는 사람', 'good'], ['안 맞는 사람', 'bad']];
      $('#cres').innerHTML = '<table class="cmpt"><thead><tr><th>브랜드</th>' + K.map(function (k) { return '<th>' + k[0] + '</th>'; }).join('') + '</tr></thead><tbody>' + s.map(function (b) { return '<tr><th scope="row"><a href="/brand/' + b + '.html">' + R[b].n + '</a></th>' + K.map(function (k) { var x = R[b][k[1]]; return '<td data-l="' + k[0] + '"><span>' + esc(k[1] === 'ok' ? x[k[2]] : x + (k[2] || '')) + '</span></td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table>';
      if (innerWidth > 640) { var tb = $('#cres table'), rw = [].slice.call(tb.rows), o = '<table><tbody>'; for (var i = 0; i < rw[0].cells.length; i++) o += '<tr>' + rw.map(function (r) { var c = r.cells[i], h = r === rw[0] || !i; return h ? '<th scope="' + (i ? 'row' : 'col') + '">' + c.innerHTML + '</th>' : '<td>' + c.innerHTML + '</td>'; }).join('') + '</tr>'; $('#cres').innerHTML = o + '</tbody></table>'; }
    }; on(C, 'change', cmp); cmp();
  }

  /* 지도 */
  $$('.pn').forEach(function (p) {
    function go() { $$('.pn').forEach(function (q) { q.setAttribute('aria-pressed', q === p); }); $$('[data-m]').forEach(function (m) { m.hidden = m.dataset.m !== p.dataset.a; }); }
    on(p, 'click', function () { go(); if (innerWidth <= 960) $('#mres').scrollIntoView(); }); on(p, 'keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } }); if (p.dataset.a === 'gangnam') p.setAttribute('aria-pressed', true);
  });

  /* 요금 */
  var W = $('#cost');
  if (W) { var calc = function () { var e = W.elements, n = Math.max(1, Math.floor(+e.n.value || 1)), w = Math.max(0, +e.w.value || 0), g = (e.u.value === 't' ? w : w * n) * (1 - Math.min(90, Math.max(0, +e.s.value || 0)) / 100), all = g + Math.max(0, +e.d.value || 0) * n + Math.max(0, +e.c.value || 0); $('#cout').innerHTML = '한 사람 ' + won(Math.ceil(all / n / 10) * 10) + '<small>' + n + '명 전체 ' + won(all) + '</small>'; }; on(W, 'input', calc); on(W, 'submit', function (e) { e.preventDefault(); }); calc(); }

  /* 쫄·탱 */
  var TM = $('#team');
  if (TM) {
    var box = $('#tm'), cn = 0, FQ = [['a', '갑자기 튀어나오면?', ['괜찮다', '놀라지만 버틴다', '못 한다']], ['b', '깜깜한 방에 먼저 들어가기', ['내가 간다', '같이면 간다', '못 한다']], ['c', '쫓아오는 연출', ['재밌다', '참을 만하다', '못 한다']]];
    var add = function () { if (cn >= 6) return toast('여섯 명까지 적을 수 있어요'); cn++; var f = D.createElement('fieldset'); f.innerHTML = '<legend>' + cn + '번째 사람</legend><label>이름<input name="n" maxlength="10" placeholder="이름"></label>' + FQ.map(function (q) { return '<label>' + q[1] + '<select name="' + q[0] + '">' + q[2].map(function (o, i) { return '<option value="' + (2 - i) + '"' + (i === 1 ? ' selected' : '') + '>' + o + '</option>'; }).join('') + '</select></label>'; }).join('') + '<label>잘하는 일<select name="r"><option value="find">구석구석 찾기</option><option value="read">글 읽고 정리하기</option><option value="solve">문제 풀기</option><option value="move">몸 쓰기</option></select></label>'; box.appendChild(f); };
    add(); add(); on($('#tadd'), 'click', add);
    on(TM, 'submit', function (e) {
      e.preventDefault(); var RN = { find: '찾는 사람. 서랍과 바닥, 벽을 맡고 찾은 것을 한곳에 모으세요', read: '정리하는 사람. 단서를 소리 내어 읽고 쓴 것과 안 쓴 것을 나누세요', solve: '푸는 사람. 자물쇠 종류를 보고 필요한 단서를 요청하세요', move: '움직이는 사람. 좁은 곳과 높은 곳, 장치를 맡으세요' };
      var P = $$('fieldset', box).map(function (f, i) { var g = function (n) { return $('[name=' + n + ']', f).value; }; return { n: g('n').trim() || (i + 1) + '번째 사람', s: +g('a') + +g('b') + +g('c'), z: Math.min(+g('a'), +g('b'), +g('c')), r: g('r') }; }), top = P.slice().sort(function (a, b) { return b.s - a.s; })[0], low = Math.min.apply(0, P.map(function (p) { return p.z; }));
      var msg = top.s < 3 ? ['공포는 다음에 하세요', '앞장설 사람이 없어요. 공포가 아닌 테마가 더 재미있을 거예요.', '/themes.html?f=1&n=' + P.length] : low === 0 ? ['긴장감까지만 추천해요', '못 견디는 연출이 있는 사람이 있어요. 공포와 스릴러를 뺀 테마부터 보세요.', '/themes.html?f=1&n=' + P.length] : ['공포도 도전할 만해요', '맨 앞은 ' + top.n + '에게 맡기세요. 처음이라면 난이도 3 이하를 고르세요.', '/themes.html?g=h&n=' + P.length];
      $('#tres').innerHTML = '<h2>' + msg[0] + '</h2><p>' + esc(msg[1]) + '</p><ul class="awl">' + P.map(function (p) { return '<li><b>' + esc(p.n) + '</b> ' + (p.s >= 5 ? '탱' : p.s >= 3 ? '반반' : '쫄') + '<span>' + RN[p.r] + '</span></li>'; }).join('') + '</ul><a class="btn p" href="' + msg[2] + '">' + P.length + '명이 할 테마 보기</a>'; $('#tres').hidden = false; $('#tres').scrollIntoView();
    });
  }

  /* 테마 이름 목록 */
  $$('#tlist').forEach(function (l) { l.innerHTML = T.map(function (t) { return '<option value="' + esc(t.n) + '">' + esc(B[t.b].n) + '</option>'; }).join(''); });

  /* 약속 */
  var I = $('#inv');
  if (I) {
    var ie = I.elements, pt = BY[new URLSearchParams(location.search).get('t')]; if (pt) ie.t.value = pt.n; ie.d.min = today(); ie.d.value = today();
    var mk = function () {
      var t = T.filter(function (x) { return x.n === ie.t.value; })[0], b = t && B[t.b], h = ie.h.value || '15:00', m = +h.slice(0, 2) * 60 + +h.slice(3) - 20; if (m < 0) m += 1440; var p2 = function (n) { return ('0' + n).slice(-2); }, d = ie.d.value ? new Date(ie.d.value + 'T00:00:00Z') : null;
      $('#iout').textContent = '방탈출 가자!\n\n테마: ' + (ie.t.value || '(테마를 고르세요)') + (b ? '\n매장: ' + b.n + (b.a ? '\n주소: ' + b.a : '') : '') + (d ? '\n날짜: ' + (d.getUTCMonth() + 1) + '월 ' + d.getUTCDate() + '일 ' + '일월화수목금토'[d.getUTCDay()] + '요일' : '') + '\n시작: ' + h + '\n만나는 시각: ' + p2(Math.floor(m / 60)) + ':' + p2(m % 60) + (ie.p.value ? '\n만날 곳: ' + ie.p.value : '') + (t && t.mi ? '\n걸리는 시간: 게임 ' + t.mi + '분, 안내까지 약 ' + (t.mi + 20) + '분' : '') + (t && t.w ? '\n요금: 1인 ' + won(t.w) + ' (확인 필요)' : '') + '\n\n준비물: 편한 바지와 신발, 양말. 술은 끝나고!' + (t && t.fe > 0 ? '\n' + (t.fe === 3 ? '공포 테마야. 무서우면 미리 말해 줘.' : '긴장감이 있는 테마야. 걱정되면 미리 말해 줘.') : '');
    }; on(I, 'input', mk); on(I, 'submit', function (e) { e.preventDefault(); }); mk();
    on($('#ishare'), 'click', function () { if (I.reportValidity()) share($('#iout').textContent); }); on($('#icopy'), 'click', function () { copy($('#iout').textContent, '약속 글을 복사했어요'); });
  }

  /* 용어, 체크리스트 */
  on($('#gq'), 'input', function (e) { var q = norm(e.target.value); $$('#glo div').forEach(function (d) { d.hidden = norm(d.textContent).indexOf(q) < 0; }); });
  if ($('#chk')) { var ci = $$('#chk input'), cv = LS.get('chk', []); ci.forEach(function (c, i) { c.checked = !!cv[i]; }); on($('#chk'), 'change', function () { LS.set('chk', ci.map(function (c) { return c.checked; })); if (ci.every(function (c) { return c.checked; })) toast('준비 끝! 재미있게 다녀오세요'); }); on($('#chkreset'), 'click', function () { ci.forEach(function (c) { c.checked = false; }); LS.set('chk', []); }); }

  /* 저장 페이지 */
  function my() { var m = $('#my'); if (!m) return; var s = saved().filter(function (i) { return BY[i]; }); m.innerHTML = s.map(function (i) { return card(BY[i]); }).join(''); $('#mynone').hidden = s.length > 0; $('#myt').hidden = !s.length; paint(); }
  on($('#myshare'), 'click', function () { share('가고 싶은 방탈출\n' + saved().filter(function (i) { return BY[i]; }).map(function (i) { return '- ' + BY[i].n + ' (' + B[BY[i].b].n + ')'; }).join('\n')); });

  /* 기록장 */
  var LF = $('#lf');
  if (LF) {
    var le = LF.elements; le.d.value = today(); le.d.max = today();
    var logs = function () { return LS.get('log', []); }, draw = function () {
      var L = logs().sort(function (a, b) { return b.d < a.d ? -1 : b.d > a.d ? 1 : b.i - a.i; }), w = L.filter(function (l) { return l.s; }).length;
      $('#lsum').innerHTML = L.length ? '<span>모두 ' + L.length + '번</span><span>성공 ' + w + '번</span><span>성공률 ' + Math.round(w / L.length * 100) + '%</span>' : '<span>첫 기록을 남겨 보세요.</span>'; $('#lt').hidden = false;
      $('#lgs').innerHTML = L.map(function (l) { return '<li><h2>' + esc(l.n) + '</h2><p class="wh">' + esc(l.d.replace(/-/g, '.')) + ' · ' + (l.s ? '탈출 성공' + (l.r ? ', ' + l.r + '분 남음' : '') : '아쉽게 실패') + ' · <span aria-label="별 ' + l.z + '개">' + '★'.repeat(l.z) + '☆'.repeat(5 - l.z) + '</span></p>' + (l.m ? '<p>' + esc(l.m) + '</p>' : '') + '<button type="button" data-del="' + l.i + '">지우기</button></li>'; }).join('');
    };
    on(LF, 'submit', function (e) { e.preventDefault(); var L = logs(); L.push({ i: Date.now(), n: le.n.value.trim(), d: le.d.value, s: +le.s.value, r: +le.s.value ? +le.r.value || 0 : 0, z: +le.z.value, m: le.m.value.trim() }); if (!LS.set('log', L)) return toast('이 브라우저에서는 저장할 수 없어요'); LF.reset(); le.d.value = today(); draw(); toast('기록했어요'); });
    on($('#lgs'), 'click', function (e) { var b = e.target.closest('[data-del]'); if (!b) return; if (b.dataset.sure) { LS.set('log', logs().filter(function (l) { return l.i !== +b.dataset.del; })); draw(); } else { b.dataset.sure = 1; b.textContent = '한 번 더 누르면 지워요'; } });
    on($('#lexp'), 'click', function () { var a = D.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(logs(), null, 1)], { type: 'application/json' })); a.download = '방탈출-기록.json'; a.click(); });
    on($('#limp'), 'change', function (e) { var f = e.target.files[0]; if (f) f.text().then(function (s) { var a = JSON.parse(s), L = logs(), h = {}; if (!Array.isArray(a)) throw 0; L.forEach(function (l) { h[l.i] = 1; }); a.forEach(function (l) { if (l && +l.i && !h[+l.i] && typeof l.n === 'string' && /^\d{4}-\d\d-\d\d$/.test(l.d)) L.push({ i: +l.i, n: l.n.slice(0, 60), d: l.d, s: l.s ? 1 : 0, r: +l.r || 0, z: Math.min(5, Math.max(1, Math.round(+l.z) || 3)), m: String(l.m || '').slice(0, 300) }); }); LS.set('log', L); draw(); toast('기록을 가져왔어요'); }).catch(function () { toast('기록 파일이 아니에요'); }); e.target.value = ''; }); draw();
  }

  /* 퍼즐과 타이머 */
  var PZ = $$('.pz');
  if (PZ.length) {
    var done = LS.get('pz', {}), ps2 = function () { var n = Object.keys(done).length; $('#pzs').textContent = n === PZ.length ? '다섯 문제를 모두 풀었어요!' : n + ' / ' + PZ.length + ' 해결'; };
    PZ.forEach(function (p, i) { function ok() { p.classList.add('ok'); $('.res', p).textContent = '찰칵! 열렸어요.'; } if (done[i]) ok(); on($('form', p), 'submit', function (e) { e.preventDefault(); var v = norm($('input', p).value); if (!v) return; crypto.subtle.digest('SHA-256', new TextEncoder().encode(v)).then(function (h) { h = [].map.call(new Uint8Array(h), function (x) { return ('0' + x.toString(16)).slice(-2); }).join('').slice(0, 16); if (h === p.dataset.a) { done[i] = 1; LS.set('pz', done); ok(); ps2(); } else $('.res', p).textContent = '아직 잠겨 있어요. 다시 생각해 보세요.'; }); }); }); ps2();
    var left = 3600, end = 0, tk, go = $('#tgo'), show = function () { $('#clock').textContent = ('0' + Math.floor(left / 60)).slice(-2) + ':' + ('0' + left % 60).slice(-2); }, stop = function () { clearInterval(tk); tk = 0; go.textContent = left ? '이어서' : '시작'; };
    on(go, 'click', function () { if (tk) return stop(); if (!left) left = 3600; end = Date.now() + left * 1000; go.textContent = '멈춤'; tk = setInterval(function () { left = Math.max(0, Math.round((end - Date.now()) / 1000)); show(); if (!left) { stop(); toast('시간이 끝났어요!'); if (navigator.vibrate) navigator.vibrate([300, 100, 300]); } }, 250); });
    $$('[data-min]').forEach(function (b) { on(b, 'click', function () { left = b.dataset.min * 60; stop(); go.textContent = '시작'; show(); }); });
  }

  /* 오류 제보 */
  var RP = $('#report'), rt = function () { var e = RP.elements; return '종류: ' + e.k.value + '\n이름: ' + e.n.value + '\n내용: ' + e.t.value + '\n확인 주소: ' + e.u.value; };
  on(RP, 'submit', function (e) { e.preventDefault(); location.href = 'mailto:yjw2172@naver.com?subject=' + encodeURIComponent('[방탈출 가이드] ' + RP.elements.k.value) + '&body=' + encodeURIComponent(rt()); }); on($('#rcopy'), 'click', function () { copy(rt(), '내용을 복사했어요'); });

  /* 설치와 오프라인 */
  var ev; on(window, 'beforeinstallprompt', function (e) { e.preventDefault(); ev = e; $$('[data-install]').forEach(function (b) { b.hidden = false; }); }); $$('[data-install]').forEach(function (b) { on(b, 'click', function () { if (ev) ev.prompt(); }); });
  if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('/sw.js');
  paint(); my(); hash();
})();
