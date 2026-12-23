/* Figure explorer.
   1. Every figure gets an "Explore" button. It opens the figure full screen, where you can zoom
      (wheel, pinch, +/-, double-click), drag to pan, and step through the chapter's figures
      (arrow keys, buttons or the strip of thumbnails). index.html#explore-20 opens Figure 20.
   2. Chart points and lines show a readout on hover, tap or keyboard focus.
   With Reduce Motion on, everything still works; it just changes instantly instead of gliding. */
(() => {
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const figs = [...document.querySelectorAll('figure.fig-svg')];
const capOf = fig => {
  let p = fig.nextElementSibling;
  for (let i = 0; p && i < 3; i++, p = p.nextElementSibling) if (p.querySelector('.cap-anchor')) return p.textContent.replace(/\s+/g, ' ').trim();
  return 'Figure ' + fig.dataset.fig;
};
const ICON = {
  open: '<svg viewBox="0 0 24 24" width="13" height="13" aria-hidden="true"><path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  prev: '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  next: '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
};

/* ---------- 2. readouts on chart points and lines ---------- */
const tip = document.createElement('div');
tip.className = 'fx-tip'; tip.setAttribute('role', 'status'); tip.hidden = true;
document.body.append(tip);
const showTip = (el, html) => {
  tip.innerHTML = html; tip.hidden = false;
  const r = el.getBoundingClientRect(), t = tip.getBoundingClientRect();
  let x = r.left + r.width / 2 - t.width / 2, y = r.top - t.height - 10;
  if (y < 6) y = r.bottom + 10;
  tip.style.left = Math.max(6, Math.min(innerWidth - t.width - 6, x)) + 'px';
  tip.style.top = y + 'px';
};
const hideTip = () => { tip.hidden = true; };
const num = s => parseFloat(String(s).replace('−', '-'));
document.querySelectorAll('svg.fg').forEach(svg => {
  svg.querySelectorAll('.ser').forEach(ser => {
    const pts = [...ser.querySelectorAll('.pt')].map(pt => {
      const t = pt.querySelector('title'); if (!t) return null;
      const label = t.textContent.trim(); t.remove();          // our readout replaces the browser's slow tooltip
      const m = label.match(/^(.*?),\s*(.*):\s*(-?[\d.]+)$/);
      pt.setAttribute('tabindex', '0'); pt.setAttribute('role', 'img'); pt.setAttribute('aria-label', label);
      const info = m ? {group: m[1], at: m[2], v: num(m[3])} : {group: '', at: label, v: NaN};
      const html = m ? `<b>${info.group}</b><span>${info.at[0].toUpperCase() + info.at.slice(1)}</span><strong>${m[3]}</strong>` : label;
      const on = () => { showTip(pt, html); svg.classList.add('fx-focus'); ser.classList.add('fx-on'); };
      const off = () => { hideTip(); svg.classList.remove('fx-focus'); ser.classList.remove('fx-on'); };
      pt.addEventListener('pointerenter', on); pt.addEventListener('pointerleave', off);
      pt.addEventListener('focus', on); pt.addEventListener('blur', off);
      pt.addEventListener('click', e => { e.stopPropagation(); on(); });
      return info;
    }).filter(Boolean);
    const line = ser.querySelector('.fg-sl');
    if (line && pts.length === 2 && !isNaN(pts[0].v)) {
      const d = pts[1].v - pts[0].v, pct = pts[0].v >= .5 && pts[1].v > 0 ? ` (${d >= 0 ? '+' : ''}${Math.round(d / Math.abs(pts[0].v) * 100)}%)` : '';
      const html = `<b>${pts[0].group}</b><span>From low to high</span><strong>${pts[0].v.toFixed(2)} → ${pts[1].v.toFixed(2)}</strong><em>${d >= 0 ? '+' : '−'}${Math.abs(d).toFixed(2)}${pct}</em>`;
      line.classList.add('fx-hit');
      line.addEventListener('pointerenter', () => { showTip(line, html); svg.classList.add('fx-focus'); ser.classList.add('fx-on'); });
      line.addEventListener('pointerleave', () => { hideTip(); svg.classList.remove('fx-focus'); ser.classList.remove('fx-on'); });
    }
  });
});
addEventListener('scroll', hideTip, {passive: true});
document.addEventListener('click', e => { if (!e.target.closest('.pt')) hideTip(); });

/* ---------- 1. the full-screen explorer ---------- */
if (!figs.length) return;
figs.forEach((fig, i) => {
  fig.classList.add('fx-host');
  const b = document.createElement('button');
  b.type = 'button'; b.className = 'fx-open'; b.innerHTML = ICON.open + 'Explore';
  b.setAttribute('aria-label', 'Explore Figure ' + fig.dataset.fig + ' full screen');
  b.addEventListener('click', () => open(i));
  fig.append(b);
});

let ov = null, cur = -1, home = null, k = 1, tx = 0, ty = 0;
const ptrs = new Map();
let pan = null, pinch = null;

function build() {
  ov = document.createElement('div');
  ov.className = 'fx' + (RM ? ' fx-still' : '');
  ov.tabIndex = -1; ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true'); ov.setAttribute('aria-label', 'Figure explorer');
  ov.innerHTML = `
    <header class="fx-top">
      <div class="fx-title"><span class="fx-n"></span><span class="fx-cap"></span></div>
      <div class="fx-zoom" role="group" aria-label="Zoom">
        <button type="button" data-z="-1" aria-label="Zoom out">−</button>
        <output class="fx-pct">100%</output>
        <button type="button" data-z="1" aria-label="Zoom in">+</button>
        <button type="button" data-z="0" class="fx-fit">Fit</button>
      </div>
      <button type="button" class="fx-x" aria-label="Close explorer">Close <kbd>Esc</kbd></button>
    </header>
    <div class="fx-stage"><div class="fx-pan"></div>
      <button type="button" class="fx-nav fx-prev" aria-label="Previous figure">${ICON.prev}</button>
      <button type="button" class="fx-nav fx-next" aria-label="Next figure">${ICON.next}</button>
      <p class="fx-hint">Scroll or pinch to zoom · drag to move · ← → for other figures</p>
    </div>
    <nav class="fx-strip" aria-label="Figures in this chapter"></nav>`;
  document.body.append(ov);
  const strip = ov.querySelector('.fx-strip');
  figs.forEach((fig, i) => {
    const t = document.createElement('button');
    t.type = 'button'; t.className = 'fx-th'; t.setAttribute('aria-label', 'Figure ' + fig.dataset.fig);
    const c = fig.querySelector('svg').cloneNode(true);
    c.removeAttribute('id'); c.querySelectorAll('[id]').forEach(n => n.removeAttribute('id'));
    c.setAttribute('aria-hidden', 'true'); c.setAttribute('focusable', 'false');
    t.append(c, Object.assign(document.createElement('span'), {textContent: fig.dataset.fig}));
    t.addEventListener('click', () => show(i));
    strip.append(t);
  });
  ov.querySelector('.fx-x').addEventListener('click', close);
  ov.querySelector('.fx-prev').addEventListener('click', () => show(cur - 1));
  ov.querySelector('.fx-next').addEventListener('click', () => show(cur + 1));
  ov.querySelectorAll('[data-z]').forEach(b => b.addEventListener('click', () => {
    const z = +b.dataset.z; z ? zoomAt(k * (z > 0 ? 1.4 : 1 / 1.4), null, true) : fit(true);
  }));
  const stage = ov.querySelector('.fx-stage');
  stage.addEventListener('wheel', e => { e.preventDefault(); zoomAt(k * Math.exp(-e.deltaY * (e.ctrlKey ? .01 : .0018)), e); }, {passive: false});
  stage.addEventListener('dblclick', e => { if (e.target.closest('button,.pt')) return; k > 1.05 ? fit(true) : zoomAt(2.2, e, true); });
  stage.addEventListener('pointerdown', e => {
    if (e.target.closest('button,.pt,.fg-leg,.fg-node')) return;
    stage.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, {x: e.clientX, y: e.clientY});
    if (ptrs.size === 1) pan = {x: e.clientX - tx, y: e.clientY - ty};
    if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; pinch = {d: Math.hypot(a.x - b.x, a.y - b.y), k}; pan = null; }
    stage.classList.add('grab');
  });
  stage.addEventListener('pointermove', e => {
    if (!ptrs.has(e.pointerId)) return;
    ptrs.set(e.pointerId, {x: e.clientX, y: e.clientY});
    if (pinch && ptrs.size === 2) {
      const [a, b] = [...ptrs.values()];
      zoomAt(pinch.k * Math.hypot(a.x - b.x, a.y - b.y) / pinch.d, {clientX: (a.x + b.x) / 2, clientY: (a.y + b.y) / 2});
    } else if (pan) { tx = e.clientX - pan.x; ty = e.clientY - pan.y; apply(); }
  });
  const up = e => { ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch = null; if (!ptrs.size) { pan = null; stage.classList.remove('grab'); } };
  stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
  new ResizeObserver(() => { if (cur >= 0 && k <= 1.001) fit(); }).observe(stage);
}

function apply(smooth) {
  const p = ov.querySelector('.fx-pan');
  p.classList.toggle('glide', !!smooth && !RM);
  p.style.transform = `translate(${tx}px,${ty}px) scale(${k})`;
  ov.querySelector('.fx-pct').textContent = Math.round(k * 100) + '%';
}
function fit(smooth) { k = 1; tx = 0; ty = 0; apply(smooth); }
function zoomAt(nk, e, smooth) {
  nk = Math.max(1, Math.min(8, nk));
  const st = ov.querySelector('.fx-stage').getBoundingClientRect();
  const cx = e ? e.clientX - st.left - st.width / 2 : 0, cy = e ? e.clientY - st.top - st.height / 2 : 0;
  // keep the point under the cursor still while scaling
  tx = cx - (cx - tx) * nk / k; ty = cy - (cy - ty) * nk / k; k = nk;
  if (k === 1) { tx = 0; ty = 0; }
  apply(smooth);
}

function putBack() {
  if (!home) return;
  home.ph.replaceWith(home.svg); home = null;
}
function show(i) {
  if (i < 0 || i >= figs.length) return;
  hideTip(); putBack();
  cur = i;
  const fig = figs[i], svg = fig.querySelector('svg');
  const ph = document.createElement('div');
  ph.className = 'fx-ph'; ph.style.height = svg.getBoundingClientRect().height + 'px';
  svg.replaceWith(ph); home = {svg, ph};            // move the live figure, so its own interactions keep working
  const pan = ov.querySelector('.fx-pan'); pan.replaceChildren(svg);
  ov.querySelector('.fx-n').textContent = `Figure ${fig.dataset.fig} · ${i + 1} of ${figs.length}`;
  ov.querySelector('.fx-cap').textContent = capOf(fig).replace(/^Figure\s*\d+:\s*/, '');
  ov.querySelector('.fx-prev').disabled = i === 0;
  ov.querySelector('.fx-next').disabled = i === figs.length - 1;
  ov.querySelectorAll('.fx-th').forEach((t, j) => {
    t.classList.toggle('on', j === i);
    if (j === i) { t.setAttribute('aria-current', 'true'); t.scrollIntoView({block: 'nearest', inline: 'center', behavior: RM ? 'auto' : 'smooth'}); }
    else t.removeAttribute('aria-current');
  });
  fit();
  if (!RM) pan.animate([{opacity: 0, transform: 'scale(.97)'}, {opacity: 1, transform: 'scale(1)'}], {duration: 260, easing: 'cubic-bezier(.2,.8,.2,1)'});
  history.replaceState(null, '', '#explore-' + fig.dataset.fig);
}
let opener = null;
function open(i) {
  if (!ov) build();
  opener = document.activeElement;
  ov.classList.add('on'); document.documentElement.classList.add('fx-lock');
  document.addEventListener('keydown', key);
  show(i);
  ov.focus({preventScroll: true});
}
function close() {
  hideTip(); putBack();
  const f = figs[cur]; cur = -1;
  ov.classList.remove('on'); document.documentElement.classList.remove('fx-lock');
  document.removeEventListener('keydown', key);
  if (/^#explore-/.test(location.hash)) history.replaceState(null, '', location.pathname + location.search);
  if (opener && opener.isConnected) opener.focus({preventScroll: true});
  else if (f) f.scrollIntoView({block: 'center'});
}
function key(e) {
  if (e.key === 'Escape') { e.preventDefault(); close(); return; }
  if (e.target.closest && e.target.closest('input,textarea')) return;
  if (e.key === 'ArrowRight') { e.preventDefault(); show(cur + 1); }
  else if (e.key === 'ArrowLeft') { e.preventDefault(); show(cur - 1); }
  else if (e.key === '+' || e.key === '=') zoomAt(k * 1.4, null, true);
  else if (e.key === '-' || e.key === '_') zoomAt(k / 1.4, null, true);
  else if (e.key === '0') fit(true);
  else if (e.key === 'Tab') {                      // keep focus inside the explorer
    const f = [...ov.querySelectorAll('button:not(:disabled),[tabindex="0"]')].filter(n => n.offsetParent || n.closest('svg'));
    const a = f[0], z = f[f.length - 1];
    if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
    else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
  }
}
const deep = () => {
  const m = location.hash.match(/^#explore-(\d+)$/); if (!m) return;
  const i = figs.findIndex(f => f.dataset.fig === m[1]);
  if (i >= 0) (cur < 0 ? open(i) : show(i));
};
deep(); addEventListener('hashchange', deep);
})();
