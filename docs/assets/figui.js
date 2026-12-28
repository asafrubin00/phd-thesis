/* Figure extras (Asaf's figure notes, 28 Dec 2026):
   - hover (or tap, on phones) a concept in a figure for a short explanation from the thesis
   - citations inside figures link to the references chapter, and preview the reference on hover
   - simple charts sit beside the text, at a smaller size, with the text wrapped around them */
(() => {
const TIPS = window.FIGTIPS || {};
const norm = s => (s || '').replace(/\s+/g, ' ').replace(/[’']/g, "'").trim().toLowerCase();
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const touch = matchMedia('(hover: none)').matches;
const here = (location.pathname.split('/').pop() || 'index.html');
const REFPAGE = '08-references.html';

/* ---------- references index (loaded once, only when a page has figure citations) ---------- */
let refs = null, refsP = null;
const loadRefs = () => refsP || (refsP = fetch('assets/refs.json').then(r => r.json()).then(j => (refs = j)).catch(() => (refs = {})));
const slug = s => s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
function lookup(cite) {                 // "Callaghan 2014 2015" -> [[id, text], ...]
  if (!refs) return [];
  const parts = cite.trim().split(/\s+/), years = parts.filter(p => /^\d{4}[a-z]?$/.test(p)), name = slug(parts.filter(p => !/^\d{4}[a-z]?$/.test(p)).join(' '));
  const out = [];
  for (const y of years) {
    const pre = `ref-${name}-${y}`;
    const hits = Object.keys(refs).filter(k => k === pre || (k.startsWith(pre) && /^[a-z]?(-\d+)?$/.test(k.slice(pre.length))));
    hits.forEach(k => out.push([k, refs[k]]));
  }
  return out;
}

/* ---------- auto-detect citations in older figures ("Rothwell, 1994", "Chesbrough, 2003a", "Patterson, et al., 2005") ---------- */
const CITE = /([A-Z][A-Za-zÀ-ÿ'’\-]+)(?:,? et al\.?|,? &(?:amp;)? ?[A-Z][A-Za-z'’\-]+)?,?\s*\(?((?:\d{4}[a-z]?(?:[,;]\s*)?)+)\)?/g;
function markCites(svg) {
  svg.querySelectorAll('text').forEach(t => {
    if (t.closest('.fg-cite') || t.querySelector('.fg-cite')) return;
    const s = t.textContent; if (!/\d{4}/.test(s)) return;
    const found = [];
    for (const m of s.matchAll(CITE)) {
      if (/^(Figure|Table|Hypothesis|Proposition|Study)$/i.test(m[1])) continue;
      found.push(m[1] + ' ' + m[2].match(/\d{4}[a-z]?/g).join(' '));
    }
    if (found.length) { t.classList.add('fg-cite', 'auto'); t.dataset.cite = found.join(' | '); }
  });
}

// a label's words, with a space where a <tspan x=...> starts a new line
const textOf = t => {            // a label's words: tspans that start a new line get a space; citations are left out
  const parts = []; t.childNodes.forEach(c => { if (c.nodeType === 3) parts.push(c.textContent);
    else if (c.tagName === 'tspan' && !c.classList.contains('fg-cite')) parts.push((c.hasAttribute('x') ? ' ' : '') + c.textContent); });
  return parts.join('').replace(/\s+/g, ' ').trim(); };

/* ---------- concept tips: by data-tip key, or by matching a node's label to a FIGTIPS entry ---------- */
function markNodes(svg, n) {
  const tips = TIPS[n]; if (!tips) return;
  const byLabel = {}; Object.keys(tips).forEach(k => { byLabel[norm(k)] = k; });
  svg.querySelectorAll('.fg-node[data-tip]').forEach(g => { if (!g.hasAttribute('tabindex')) g.setAttribute('tabindex', '0'); });
  // older figures: a <g> (box + label) or a lone <text> whose words equal a key
  const seen = new Set();
  svg.querySelectorAll('text').forEach(t => {
    const g = t.closest('g:not(svg)') && t.closest('g').querySelectorAll('text').length <= 3 ? t.closest('g') : t;
    if (seen.has(g) || g.closest('.fg-node[data-tip]')) return; seen.add(g);
    const label = norm((g.tagName === 'text' ? [g] : [...g.querySelectorAll('text')]).map(textOf).join(' '));
    const key = byLabel[label] || byLabel[label.replace(/\s*\([^)]*\)\s*$/, '')];
    if (!key) return;
    g.classList.add('fg-node', 'auto'); g.dataset.tip = key; g.setAttribute('tabindex', '0');
  });
}

/* ---------- the bubble ---------- */
const tip = document.createElement('div'); tip.className = 'fg-tip'; tip.setAttribute('role', 'tooltip'); tip.hidden = true;
document.body.append(tip);
let cur = null, pinned = false;
function place(el, ev) {
  const r = el.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight, pad = 10;
  let x = ev && ev.clientX != null && !touch ? ev.clientX + 14 : r.left + r.width / 2 - w / 2;
  let y = ev && ev.clientY != null && !touch ? ev.clientY + 18 : r.bottom + 10;
  if (y + h > innerHeight - pad) y = (ev && ev.clientY != null && !touch ? ev.clientY - 14 : r.top - 10) - h;
  x = Math.max(pad, Math.min(innerWidth - w - pad, x)); y = Math.max(pad, y);
  tip.style.left = x + 'px'; tip.style.top = y + 'px';
}
function contentFor(el) {
  if (el.classList.contains('fg-cite')) {
    const list = el.dataset.cite.split('|').flatMap(c => lookup(c));
    if (!refs) { loadRefs().then(() => { if (cur === el) show(el); }); return '<span class="k">Reference</span>Loading…'; }
    if (!list.length) return `<span class="k">Reference</span>${esc(el.dataset.cite.replace(/\|/g, ';'))}`;
    return '<span class="k">Reference' + (list.length > 1 ? 's' : '') + '</span>' +
      list.slice(0, 4).map(([k, t]) => `<a href="${REFPAGE}#${k}">${esc(t.length > 220 ? t.slice(0, 217) + '…' : t)}</a>`).join('') +
      (touch ? '' : '<span class="h">Click to open in References</span>');
  }
  const fig = el.closest('figure[data-fig]'), n = fig ? fig.dataset.fig : (el.closest('svg') || {}).dataset?.fig, key = el.dataset.tip;   // the explorer moves the svg out of its figure
  const text = TIPS[n] && TIPS[n][key];
  if (!text) return '';
  const title = el.dataset.title || (el.tagName === 'text' ? textOf(el) : (el.querySelector('text') ? [...el.querySelectorAll('text')].map(textOf).join(' ') : key));
  return `<span class="k">${esc(title.replace(/\s+/g, ' ').trim())}</span>${esc(text)}`;
}
function show(el, ev) {
  const html = contentFor(el); if (!html) return hide();
  cur = el; tip.innerHTML = html; tip.hidden = false; tip.classList.toggle('pin', pinned);
  place(el, ev);
  document.querySelectorAll('.fg-hot').forEach(x => x !== el && x.classList.remove('fg-hot')); el.classList.add('fg-hot');
}
function hide() { cur = null; pinned = false; tip.hidden = true; document.querySelectorAll('.fg-hot').forEach(x => x.classList.remove('fg-hot')); }
const target = e => e.target.closest && e.target.closest('figure[data-fig] .fg-node[data-tip], figure[data-fig] .fg-cite[data-cite], .fx .fg-node[data-tip], .fx .fg-cite[data-cite]');

if (!touch) {
  document.addEventListener('pointerover', e => { if (pinned) return; const t = target(e); if (t) show(t, e); });
  document.addEventListener('pointermove', e => { if (cur && !pinned && target(e) === cur) place(cur, e); });
  document.addEventListener('pointerout', e => { if (pinned || !cur) return; const t = target(e); if (t && !t.contains(e.relatedTarget) && !tip.contains(e.relatedTarget)) hide(); });
}
document.addEventListener('click', e => {
  if (tip.contains(e.target)) return;                       // links inside the bubble work as links
  const t = target(e);
  if (!t) { if (cur) hide(); return; }
  if (t.classList.contains('fg-cite') && !touch) {        // desktop: a click on a citation opens it
    const l = lookup(t.dataset.cite.split('|')[0]); if (l.length) { location.href = `${REFPAGE}#${l[0][0]}`; return; }
  }
  e.stopPropagation(); pinned = true; show(t, e);          // touch (or a tip): tap to open, tap elsewhere to close
}, true);
document.addEventListener('focusin', e => { const t = target(e); if (t) show(t); });
document.addEventListener('focusout', e => { if (target(e) && !pinned) hide(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && cur) hide(); if (e.key === 'Enter' && target(e) && target(e).classList.contains('fg-cite')) target(e).dispatchEvent(new MouseEvent('click', {bubbles: true})); });
addEventListener('scroll', () => { if (cur && !pinned) hide(); else if (cur) place(cur); }, {passive: true});

/* ---------- wire up every figure ---------- */
let anyCite = false;
document.querySelectorAll('figure.fig-svg[data-fig]').forEach(fig => {
  const svg = fig.querySelector('svg'); if (!svg) return;
  const n = fig.dataset.fig; svg.dataset.fig = n;
  markNodes(svg, n); markCites(svg);
  svg.querySelectorAll('.fg-cite').forEach(c => { anyCite = true; c.setAttribute('tabindex', '0'); c.setAttribute('role', 'link'); });
  if (svg.querySelector('.fg-node[data-tip], .fg-cite')) fig.classList.add('has-tips');
});
if (anyCite) (window.requestIdleCallback || setTimeout)(loadRefs);

/* ---------- figures with a second view (Figure 3: an illustrative example) ---------- */
document.querySelectorAll('figure.fig-svg[data-fig]').forEach(fig => {
  const svg = fig.querySelector('svg'); if (!svg || !svg.querySelector('.fg-view-ex')) return;
  const bar = document.createElement('div'); bar.className = 'fg-views'; bar.setAttribute('role', 'tablist');
  bar.innerHTML = '<button type="button" role="tab" aria-selected="true" data-v="">The theory</button><button type="button" role="tab" aria-selected="false" data-v="ex">Example: Apple</button>';
  bar.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return;
    bar.querySelectorAll('button').forEach(x => x.setAttribute('aria-selected', x === b));
    svg.classList.toggle('show-ex', b.dataset.v === 'ex'); });
  fig.prepend(bar);
});

/* ---------- simple charts float beside the text, caption included ---------- */
const WRAP = new Set([4, 5, 7, 11, 13, 14, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33]);
document.querySelectorAll('figure.fig-svg[data-fig]').forEach(fig => {
  if (!WRAP.has(+fig.dataset.fig) || fig.parentElement.classList.contains('fig-float')) return;
  const box = document.createElement('div'); box.className = 'fig-float';
  let cap = fig.nextElementSibling;
  while (cap && !(cap.tagName === 'P' && cap.querySelector('.cap-anchor[id^="figure-"]')) && cap.tagName !== 'H2' && cap.tagName !== 'H3' && !cap.matches('figure, .tw')) cap = cap.nextElementSibling;
  fig.before(box); box.append(fig);
  if (cap && cap.tagName === 'P' && cap.querySelector('.cap-anchor[id^="figure-"]')) box.append(cap);
  fig.classList.add('fig-wrap');
});

/* A float only works with enough text beside it. Otherwise pull it up beside the paragraph before
   (at most two), and if that still leaves a gap, show it on its own, centred, at a modest size. */
const STOP = 'h1,h2,h3,h4,h5,h6,.tw,figure,hr,blockquote,.fig-float,table,.callout,div.cell';
function beside(box) {
  const top = box.getBoundingClientRect().top; let last = null, el = box.nextElementSibling;
  while (el && !el.matches(STOP)) { last = el; el = el.nextElementSibling; }
  return last ? last.getBoundingClientRect().bottom - top : 0;
}
function fit() {
  const wide = matchMedia('(min-width:900px)').matches;
  document.querySelectorAll('.fig-float').forEach(box => {
    box.classList.remove('solo');
    if (box._home) { box._home.after(box); }           // back to where the caption put it
    if (!wide) return;
    const need = box.getBoundingClientRect().height * 0.8;
    if (beside(box) >= need) return;
    if (!box._home) box._home = box.previousElementSibling;
    for (let i = 0; i < 2; i++) {
      const prev = box.previousElementSibling;
      if (!prev || prev.tagName !== 'P' || prev.querySelector('.cap-anchor')) break;
      prev.before(box);
      if (beside(box) >= need) return;
    }
    box._home && box._home.after(box);
    box.classList.add('solo');
  });
}
let ft; fit(); addEventListener('load', fit); addEventListener('resize', () => { clearTimeout(ft); ft = setTimeout(fit, 150); });
})();
