{
const N = window.NAV || {pages: [], tables: [], figures: []};
const here = (location.pathname.split('/').pop() || 'index.html').replace(/\.html$/, '') || 'index';
const body = document.getElementById('np-body');
const search = document.getElementById('np-search');
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const href = (file, id) => (file === here && id ? '#' + id : file + '.html' + (id ? '#' + id : ''));
const caret = '<svg viewBox="0 0 10 10" width="9" height="9" aria-hidden="true"><path d="M3 1.5 7 5l-4 3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
let tab = 'contents';
try { tab = sessionStorage.getItem('np-tab') || 'contents'; } catch (e) {}

/* ---- tables (Asaf's notes, 25 Dec): even columns, one-line label cells, group rows that span
   the table, no header rows repeated at old page breaks, significance notes in small print ---- */
const norm = el => el.textContent.replace(/\s+/g, ' ').trim().toLowerCase();
const NUM = /^([\s\-–−+.,:;%()<>=*±\d]*|N\/A|n\/a)$/;
document.querySelectorAll('main table').forEach(t => {
  t.querySelectorAll('colgroup').forEach(c => c.remove());
  const rows = [...t.rows]; if (!rows.length) return;
  const n = Math.max(...rows.map(r => r.cells.length));
  const head = rows[0], hn = norm(head), hc = [...head.cells].map(norm);
  rows.slice(1).forEach(r => {
    if (hn && norm(r) === hn) { r.remove(); return; }
    // a header repeated with some cells left blank ("| Hypothesis | Relationship |")
    const cs = [...r.cells]; if (cs.length !== hc.length) return;
    const filled = cs.filter(c => norm(c));
    if (filled.length >= 2 && cs.every((c, i) => !norm(c) || norm(c) === hc[i])) r.remove();
  });
  [...t.tBodies].forEach(tb => [...tb.rows].forEach(r => {
    const cs = [...r.cells];
    const fi = cs.map(c => !!norm(c)), one = fi.filter(Boolean).length === 1 ? fi.indexOf(true) : -1;
    if (cs.length === n && n > 2 && (one === 0 || one === 1)) {
      // a section label alone in its row: let it run across the table
      const keep = cs[one]; cs.forEach(c => c !== keep && c.remove()); keep.colSpan = n; r.classList.add('t-group');
    } else if (cs.length === n && n === 2 && one === 0) {
      cs[1].remove(); cs[0].colSpan = 2; r.classList.add('t-group');
    } else if (cs.length < n && cs.length <= 2 && cs[cs.length - 1].colSpan > 1) r.classList.add('t-group');
  }));
  const full = [...t.rows].filter(r => r.cells.length === n && !r.classList.contains('t-group'));
  if (!full.length) return;
  const body = full.filter(r => r.parentElement.tagName !== 'THEAD' && r !== head);
  const stat = [];
  for (let i = 0; i < n; i++) {
    const txt = body.map(r => r.cells[i].textContent.replace(/\s+/g, ' ').trim());
    const lens = txt.map(x => x.length), mx = Math.max(0, ...lens);
    const avg = lens.reduce((a, b) => a + b, 0) / (lens.length || 1);
    stat.push({i, mx, avg, num: txt.length > 0 && txt.every(x => NUM.test(x)) && txt.some(x => /\d/.test(x))});
  }
  // the column with the most text wraps; every other column stays on one line
  const top = Math.max(...stat.map(c => c.avg));
  const prose = stat.filter(c => c.avg === top || (c.avg > 30 && c.avg >= top * .6)).map(c => c.i);
  const nw = stat.filter(c => !prose.includes(c.i) && c.mx <= 64).sort((a, b) => b.mx - a.mx).map(c => c.i);
  t._nw = nw;
  if (n >= 7) t.classList.add('t-dense');
  [...head.cells].forEach(c => c.classList.add('t-hd'));
  [...t.rows].forEach(r => { if (r.cells.length !== n) return;
    stat.forEach(c => { if (c.num) r.cells[c.i].classList.add('t-num'); else if (c.mx <= 8 && c.mx > 0) r.cells[c.i].classList.add('t-short'); });
    if (r.parentElement.tagName !== 'THEAD' && r !== head) nw.forEach(i => r.cells[i].classList.add('t-nw')); });
  [...t.rows].forEach(r => { if (r.cells.length === n) prose.forEach(i => { if (stat[i].avg > 24) r.cells[i].classList.add('t-prose'); }); });
});
document.querySelectorAll('main table').forEach(t => {
  if (t.parentElement.classList.contains('tw')) return;
  const w = document.createElement('div'); w.className = 'tw'; t.before(w); w.append(t);
  // significance notes (* / ** lines) under a table: one line of small print
  const notes = [];
  for (let p = w.nextElementSibling; p && p.tagName === 'P' && /^\*{1,3}\s*-?\s*\S/.test(p.textContent.trim()) && /signific|p\s*[<>=]/i.test(p.textContent); p = p.nextElementSibling) notes.push(p);
  if (notes.length) {
    const box = document.createElement('p'); box.className = 't-note';
    box.innerHTML = notes.map(p => '<span>' + p.innerHTML.trim().replace(/^(\*+)\s*-\s*/, '$1 ').replace(/^(\*+)(?=[^\s*])/, '$1 ') + '</span>').join('');
    notes[0].before(box); notes.forEach(p => p.remove());
  }
  const next = w.nextElementSibling;
  if (next && next.tagName === 'P' && /^(AR = |Note[s]?[:.])/.test(next.textContent.trim())) next.classList.add('t-note');
});
// if a table can't fit with its one-line columns, let the longest of them wrap, one at a time
function fitTables() {
  document.querySelectorAll('main .tw > table').forEach(t => {
    const w = t.parentElement, nw = t._nw || [];
    nw.forEach(i => [...t.rows].forEach(r => r.cells[i] && r.cells[i].classList.contains('t-free') && r.cells[i].classList.replace('t-free', 't-nw')));
    for (const i of nw) {
      if (t.scrollWidth <= w.clientWidth + 1) break;
      [...t.rows].forEach(r => r.cells[i] && r.cells[i].classList.contains('t-nw') && r.cells[i].classList.replace('t-nw', 't-free'));
    }
  });
}
fitTables();
{ let ft; addEventListener('resize', () => { clearTimeout(ft); ft = setTimeout(fitTables, 150); });
  if (document.fonts) document.fonts.ready.then(fitTables); }

/* ---- contents tree ---- */
function splitNum(t) { const m = t.match(/^(\d+(?:\.\d+)*\.?)\s+(.*)$/); return m ? [m[1].replace(/\.$/, ''), m[2]] : ['', t]; }
function node(h, file) {
  const kids = h.c && h.c.length;
  const [n, t] = splitNum(h.t);
  return `<li class="closed" data-id="${esc(h.id)}"><div class="row"><button class="car${kids ? '' : ' none'}" aria-label="Show sub-sections" tabindex="${kids ? 0 : -1}">${caret}</button>` +
    `<a href="${href(file, h.id)}" data-id="${esc(h.id)}">${n ? `<span class="n">${esc(n)}</span>` : ''}${esc(t)}</a></div>` +
    (kids ? `<ul>${h.c.map(k => node(k, file)).join('')}</ul>` : '') + '</li>';
}
function page(p) {
  const kids = p.heads && p.heads.length;
  const open = p.file === here ? '' : 'closed';
  const m = p.title.match(/^Chapter (\d+): (.*)$/);
  const label = m ? `<span class="n">${m[1]}</span>${esc(m[2])}` : esc(p.title);
  return `<li class="${open}" data-file="${p.file}"><div class="row${p.file === here ? ' here' : ''}"><button class="car${kids ? '' : ' none'}" aria-label="Show sections" tabindex="${kids ? 0 : -1}">${caret}</button>` +
    `<a href="${p.file === here ? '#' : p.file + '.html'}">${label}</a></div>` +
    (kids ? `<ul>${p.heads.map(h => node(h, p.file)).join('')}</ul>` : '') + '</li>';
}
function contents() {
  const front = N.pages.filter(p => p.kind === 'front'), ch = N.pages.filter(p => p.kind === 'chapter'), back = N.pages.filter(p => p.kind === 'back');
  return `<div class="np-tools"><span>${ch.length} chapters</span><span><button data-all="open">Expand all</button><button data-all="close">Collapse</button></span></div>` +
    `<ul class="tree">${front.map(page).join('')}</ul><div class="np-group">The thesis</div>` +
    `<ul class="tree">${ch.map(page).join('')}</ul><div class="np-group">Back matter</div><ul class="tree">${back.map(page).join('')}</ul>`;
}
function list(items, letter) {
  let out = '', last = '';
  items.forEach(it => {
    if (it.ch !== last) { out += `<div class="np-group">${esc(it.ch)}</div>`; last = it.ch; }
    out += `<a class="item" href="${href(it.file, it.id)}"><b>${letter}${esc(it.n)}</b><span>${esc(it.t)}</span></a>`;
  });
  return out || '<div class="np-empty">Nothing here.</div>';
}
function pdfs() {
  const ps = N.pages.filter(p => p.kind !== 'front');
  return `<a class="item" href="pdf/thesis.pdf"><b>ALL</b><span>Full thesis</span></a><div class="np-group">By chapter</div>` +
    ps.map(p => { const m = p.title.match(/^Chapter (\d+): (.*)$/); return `<a class="item" href="pdf/${p.file}.pdf"><b>${m ? 'CH' + m[1] : '·'}</b><span>${esc(m ? m[2] : p.title)}</span></a>`; }).join('');
}
function render() {
  document.querySelectorAll('.tabs button').forEach(b => b.setAttribute('aria-selected', b.dataset.tab === tab));
  body.innerHTML = tab === 'contents' ? contents() : tab === 'tables' ? list(N.tables, 'T') : tab === 'figures' ? list(N.figures, 'F') : pdfs();
  if (tab === 'contents') markCurrent(curId, true);
}

/* ---- search: titles instantly, full text from search.json ---- */
let full = null;
function loadFull() {
  if (full) return Promise.resolve(full);
  return fetch('search.json').then(r => r.json()).then(j => (full = j)).catch(() => (full = []));
}
function flat() {
  const out = [];
  const walk = (h, p) => { out.push({t: h.t, file: p.file, id: h.id, k: p.title.replace(/:.*/, '')}); (h.c || []).forEach(k => walk(k, p)); };
  N.pages.forEach(p => { out.push({t: p.title, file: p.file, id: '', k: 'Page'}); (p.heads || []).forEach(h => walk(h, p)); });
  N.tables.forEach(t => out.push({t: 'Table ' + t.n + ': ' + t.t, file: t.file, id: t.id, k: t.ch}));
  N.figures.forEach(t => out.push({t: 'Figure ' + t.n + ': ' + t.t, file: t.file, id: t.id, k: t.ch}));
  return out;
}
const FLAT = flat();
function doSearch(q) {
  q = q.trim().toLowerCase();
  if (!q) { render(); return; }
  const titles = FLAT.filter(x => x.t.toLowerCase().includes(q)).slice(0, 30);
  let html = `<div class="np-group">Titles · ${titles.length}${titles.length === 30 ? '+' : ''}</div>` +
    (titles.map(x => `<a class="item" href="${href(x.file, x.id)}"><span>${esc(x.t)}<small>${esc(x.k)}</small></span></a>`).join('') || '<div class="np-empty">No titles match.</div>');
  body.innerHTML = html + '<div class="np-group">In the text</div><div id="np-full" class="np-empty">Searching…</div>';
  loadFull().then(j => {
    if (search.value.trim().toLowerCase() !== q) return;
    const el = document.getElementById('np-full'); if (!el) return;
    const hits = [];
    for (const d of j) {
      const t = (d.text || ''), i = t.toLowerCase().indexOf(q);
      if (i < 0) continue;
      const file = (d.href || '').split('#')[0].replace(/\.html$/, ''), id = (d.href || '').split('#')[1] || '';
      hits.push({file, id, sec: d.section || d.title || '', snip: t.slice(Math.max(0, i - 50), i + q.length + 70)});
      if (hits.length >= 40) break;
    }
    if (!hits.length) { el.textContent = j.length ? 'No matches in the text.' : 'Full-text search needs the published site.'; return; }
    el.outerHTML = hits.map(h => {
      const s = esc(h.snip), r = new RegExp(q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'ig');
      return `<a class="item" href="${href(h.file, h.id)}"><span>…${s.replace(r, m => `<mark>${m}</mark>`)}…<small>${esc(h.sec)}</small></span></a>`;
    }).join('');
  });
}
let st; search.addEventListener('input', () => { clearTimeout(st); st = setTimeout(() => doSearch(search.value), 120); });
search.addEventListener('keydown', e => { if (e.key === 'Escape') { search.value = ''; render(); } });

/* ---- interactions ---- */
document.querySelector('.tabs').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  tab = b.dataset.tab; try { sessionStorage.setItem('np-tab', tab); } catch (e) {}
  search.value = ''; render();
  try { body.scrollTop = +sessionStorage.getItem('np-scroll-' + tab) || 0; } catch (e) {}
});
body.addEventListener('click', e => {
  const c = e.target.closest('.car'); if (c) { c.closest('li').classList.toggle('closed'); return; }
  const all = e.target.closest('[data-all]');
  if (all) { body.querySelectorAll('.tree li').forEach(li => li.classList.toggle('closed', all.dataset.all === 'close')); return; }
  const a = e.target.closest('a'); if (a) closePanel();
});

/* ---- highlight where the reader is ---- */
let curId = '';
function markCurrent(id, scroll) {
  body.querySelectorAll('.row.cur').forEach(r => r.classList.remove('cur'));
  if (!id) return;
  const li = body.querySelector(`li[data-id="${CSS.escape(id)}"]`); if (!li) return;
  li.firstElementChild.classList.add('cur');
  for (let p = li.parentElement.closest('li'); p; p = p.parentElement.closest('li')) p.classList.remove('closed');
}
const secs = [...document.querySelectorAll('main section[id]')];
if (secs.length && 'IntersectionObserver' in window) {
  const vis = new Map();
  const io = new IntersectionObserver(es => {
    es.forEach(x => vis.set(x.target, x.isIntersecting ? x.boundingClientRect.top : null));
    let best = null, bt = Infinity;
    // deepest section whose heading has passed the top third of the screen
    for (const s of secs) { const t = s.getBoundingClientRect().top; if (t < innerHeight * 0.33 && s.offsetHeight) { best = s; } }
    const id = best ? best.id : '';
    if (id !== curId) { curId = id; if (tab === 'contents' && !search.value) markCurrent(id, true); }
  }, {rootMargin: '0px 0px -60% 0px'});
  secs.forEach(s => io.observe(s));
}

/* ---- theme + mobile panel ---- */
document.getElementById('theme-btn').addEventListener('click', () => {
  const r = document.documentElement, t = r.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  r.setAttribute('data-theme', t); r.setAttribute('data-bs-theme', t);
  try { localStorage.setItem('thesis-theme', t); } catch (e) {}
});
const panel = document.getElementById('navpanel'), scrim = document.getElementById('scrim'), mb = document.getElementById('menu-btn');
function closePanel() { panel.classList.remove('open'); scrim.classList.remove('open'); mb.setAttribute('aria-expanded', 'false'); }
mb.addEventListener('click', () => { const o = !panel.classList.contains('open'); panel.classList.toggle('open', o); scrim.classList.toggle('open', o); mb.setAttribute('aria-expanded', o); });
scrim.addEventListener('click', closePanel);
document.addEventListener('keydown', e => { if (e.key === 'Escape') closePanel(); if (e.key === '/' && document.activeElement !== search && !e.metaKey && !e.ctrlKey) { e.preventDefault(); search.focus(); } });

render();
/* keep the list where the reader left it, also across pages (it only moves when they scroll it) */
{ const key = () => 'np-scroll-' + tab;
  try { const y = +sessionStorage.getItem(key()); if (y) body.scrollTop = y; } catch (e) {}
  const save = () => { try { sessionStorage.setItem(key(), body.scrollTop); } catch (e) {} };
  body.addEventListener('click', e => { if (e.target.closest('a')) save(); }, true);
  addEventListener('pagehide', save);
  let sv; body.addEventListener('scroll', () => { clearTimeout(sv); sv = setTimeout(() => { try { sessionStorage.setItem(key(), body.scrollTop); } catch (e) {} }, 80); }, {passive: true}); }
}
{ const hd = document.getElementById('site-head');
  const setH = () => document.documentElement.style.setProperty('--hh', hd.offsetHeight + 'px');
  setH(); new ResizeObserver(setH).observe(hd); }

{ const seg = document.getElementById('width-seg');
  const sync = () => { const w = document.documentElement.getAttribute('data-width') || 'hybrid';
    seg.querySelectorAll('button').forEach(b => b.setAttribute('aria-checked', b.dataset.w === w)); };
  seg.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return;
    document.documentElement.setAttribute('data-width', b.dataset.w);
    try { localStorage.setItem('thesis-width', b.dataset.w); } catch (e) {} sync(); });
  sync(); }

/* ---- links to a figure or table land on the TOP of the figure / table, not the caption ---- */
(() => {
  const targetFor = id => {
    const a = document.getElementById(id); if (!a) return null;
    if (/^figure-/.test(id)) {
      // the caption sits under the figure: walk back to the figure itself
      let el = a.closest('p') || a;
      for (let prev = el.previousElementSibling, i = 0; prev && i < 4; prev = prev.previousElementSibling, i++)
        if (prev.matches('figure, .quarto-figure, .fig-svg, p:has(img), div:has(> figure)')) return prev;
      return el;
    }
    return a.closest('p') || a;      // table captions sit above the table
  };
  const go = (id, smooth) => {
    const t = targetFor(id); if (!t) return false;
    const hh = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hh')) || 74;
    scrollTo({top: t.getBoundingClientRect().top + scrollY - hh - 14, behavior: 'instant'});
    return true;
  };
  const isFT = id => /^(figure|table)-/.test(id);
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href*="#"]'); if (!a) return;
    const u = new URL(a.href, location.href), id = decodeURIComponent(u.hash.slice(1));
    if (!isFT(id) || u.pathname !== location.pathname) return;
    if (go(id)) { e.preventDefault(); history.pushState(null, '', '#' + id); }
  });
  const onLoad = () => { const id = decodeURIComponent(location.hash.slice(1)); if (isFT(id)) { go(id); setTimeout(() => go(id), 400); setTimeout(() => go(id), 1200); } };
  if (document.readyState === 'complete') onLoad(); else addEventListener('load', onLoad);
  addEventListener('hashchange', onLoad);
})();
