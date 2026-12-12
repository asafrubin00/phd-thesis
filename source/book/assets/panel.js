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

/* ---- move Quarto's content next to the panel; wrap tables for scrolling ---- */
/* tables: drop Word's fixed column widths, drop header rows repeated at old page breaks,
   and give text-heavy columns a fair minimum width so no column gets squashed */
const norm = el => el.textContent.replace(/\s+/g, ' ').trim().toLowerCase();
document.querySelectorAll('main table').forEach(t => {
  t.querySelectorAll('colgroup').forEach(c => c.remove());
  const rows = [...t.rows]; if (!rows.length) return;
  const hn = norm(rows[0]);
  if (hn) rows.slice(1).forEach(r => { if (norm(r) === hn) r.remove(); });
  const full = [...t.rows].filter(r => r.cells.length === Math.max(...[...t.rows].map(x => x.cells.length)));
  if (!full.length) return;
  const n = full[0].cells.length;
  for (let i = 0; i < n; i++) {
    const lens = full.map(r => r.cells[i].textContent.replace(/\s+/g, ' ').trim().length);
    const avg = lens.reduce((a, b) => a + b, 0) / lens.length, mx = Math.max(...lens);
    if (mx <= 4) continue;
    const w = avg > 20 ? Math.min(34, 12 + avg / 5) : Math.min(16, Math.max(7, avg * 0.9));
    full[0].cells[i].style.minWidth = w.toFixed(0) + 'ch';
  }
});
document.querySelectorAll('main table').forEach(t => {
  if (t.parentElement.classList.contains('tw')) return;
  const w = document.createElement('div'); w.className = 'tw'; t.before(w); w.append(t);
});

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
  if (scroll) li.firstElementChild.scrollIntoView({block: 'nearest'});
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
    scrollTo({top: t.getBoundingClientRect().top + scrollY - hh - 14, behavior: smooth ? 'smooth' : 'auto'});
    return true;
  };
  const isFT = id => /^(figure|table)-/.test(id);
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href*="#"]'); if (!a) return;
    const u = new URL(a.href, location.href), id = decodeURIComponent(u.hash.slice(1));
    if (!isFT(id) || u.pathname !== location.pathname) return;
    if (go(id, true)) { e.preventDefault(); history.pushState(null, '', '#' + id); }
  });
  const onLoad = () => { const id = decodeURIComponent(location.hash.slice(1)); if (isFT(id)) { go(id); setTimeout(() => go(id), 400); setTimeout(() => go(id), 1200); } };
  if (document.readyState === 'complete') onLoad(); else addEventListener('load', onLoad);
  addEventListener('hashchange', onLoad);
})();
