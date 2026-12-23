/* Thesis map: an explorable picture of the whole thesis.
   Literature band -> the model (hypotheses as arrows) -> the studies.
   Click anything to fly to it; every card links into the text. */
{
const M = window.MAP;
const NS = 'http://www.w3.org/2000/svg';
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const here = (location.pathname.split('/').pop() || 'index.html').replace(/\.html$/, '') || 'index';
const href = l => (l.f === here ? '#' + l.id : l.f + '.html#' + l.id);


const L5 = (f, id, t) => `<a href="${f === here ? '#' + id : f + '.html#' + id}">${t} →</a>`;
const SIMPLE = `
<div class="tms-in">
  <p class="tms-lede">The thesis in five steps</p>
  <ol class="tms-steps">
    <li><span class="tms-n">1</span><h3>The problem</h3><p>New ways of producing knowledge, like crowdsourcing and crowdfunding, can make problem-solving much faster and cheaper. Academic research has been slow to use them.</p>${L5('01-introduction', 's-1-2', 'Background')}</li>
    <li><span class="tms-n">2</span><h3>The question</h3><p>Are researchers who readily take up these new technologies and methods more productive? The thesis calls this readiness <b>technological propensity</b>.</p>${L5('01-introduction', 's-1-6', 'Research questions')}</li>
    <li><span class="tms-n">3</span><h3>Other variables</h3><p>Personality, motivational values, work climate and human capital (education and experience), plus differences by gender and field of study.</p>${L5('02-literature-review', 's-2-5', 'The determinants')}</li>
    <li><span class="tms-n">4</span><h3>Three studies</h3><p>Interviews with award-winning scientists, including three Nobel laureates. A survey of South African academic researchers. A survey of crowd-workers on Amazon Mechanical Turk.</p>${L5('03-methodology', 's-3-4', 'Methodology')}</li>
    <li><span class="tms-n">5</span><h3>Findings</h3><p>The link depends on context. These new methods suit some kinds of academic research as a complement, and may speed up breakthrough research. Values and human capital can change the relationship.</p>${L5('07-conclusion', 's-7-3', 'Summary of findings')}</li>
  </ol>
  <button class="tms-go" data-full>Explore the full map of hypotheses and results</button>
</div>`;

/* two layouts: wide screens and tall (phone) screens */
const LAY = {
  wide: {w: 1600, h: 1020, nw: 236, nh: 64, fs: 17, ss: 12, bigR: 92,
    bands: {lit: [40, 40, 1520, 150, 'Theoretical foundation', 'Chapter 2'], core: [40, 215, 1520, 600, 'Research model', 'Hypotheses · click an arrow for the result'], study: [40, 840, 1520, 160, 'Studies and findings', 'Chapters 3 to 7']},
    p: {km: [190, 125], g6: [490, 125], oi: [790, 125], cs: [1090, 125], cf: [1390, 125],
        tp: [330, 450], hci: [330, 720], mv: [800, 430], pe: [800, 560], wc: [800, 690], pr: [1260, 560], ge: [1420, 300], fs: [1420, 790],
        m3: [170, 940], s1: [420, 940], s2: [680, 940], s3: [940, 940], d6: [1190, 940], c7: [1430, 940]}},
  wideVia: {'e-a1': [800, 210], 'e-b1': [800, 900]},
  tall: {w: 640, h: 1470, nw: 250, nh: 66, fs: 19, ss: 13, bigR: 86,
    bands: {lit: [16, 20, 608, 270, 'Theoretical foundation', 'Chapter 2'], core: [16, 310, 608, 780, 'Research model', 'Tap an arrow for the result'], study: [16, 1110, 608, 340, 'Studies and findings', 'Chapters 3 to 7']},
    p: {km: [170, 105], g6: [470, 105], oi: [170, 185], cs: [470, 185], cf: [320, 255],
        hci: [160, 400], mv: [480, 400], tp: [170, 640], pr: [470, 760], pe: [160, 900], wc: [480, 960], ge: [160, 1050], fs: [480, 1050],
        m3: [170, 1210], s1: [470, 1210], s2: [170, 1290], s3: [470, 1290], d6: [170, 1370], c7: [470, 1370]}}
};

const status = e => {
  if (e.k !== 'hyp' && e.k !== 'mod') return 'feed';
  const rs = e.h.flatMap(c => ['AR', 'CW'].map(s => M.hyp[c].res[s]).filter(Boolean));
  return rs.some(r => r.sig) ? 'sig' : 'ns';
};
const nodeById = Object.fromEntries(M.nodes.map(n => [n.id, n]));
const edgeById = Object.fromEntries(M.edges.filter(e => e.id).map(e => [e.id, e]));

function wrap(t, max) {
  const out = []; let line = '';
  for (const w of t.split(' ')) { if ((line + ' ' + w).trim().length > max && line) { out.push(line); line = w; } else line = (line + ' ' + w).trim(); }
  if (line) out.push(line); return out;
}
function el(tag, attrs, parent) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.append(e); return e; }

function build(host, opts = {}) {
  host.innerHTML = `<canvas class="tm-stars"></canvas><svg class="tm-svg" role="img" aria-label="Interactive map of the thesis"></svg>
    <div class="tm-ctrl"><button data-z="in" aria-label="Zoom in">+</button><button data-z="out" aria-label="Zoom out">−</button><button data-z="home" aria-label="Show whole map"><svg viewBox="0 0 24 24" width="15" height="15"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></div>
    <div class="tm-legend"><span><i class="lg sig"></i>Significant in at least one sample</span><span><i class="lg ns"></i>Not significant</span><span><i class="lg mod"></i>Moderation</span></div>
    <div class="tm-hint">Click any box or arrow · drag to move · ${opts.overlay ? 'scroll' : 'pinch or ⌘+scroll'} to zoom</div>
    <aside class="tm-card" aria-live="polite" hidden></aside>
    <div class="tm-mode" role="tablist" aria-label="Map view"><button role="tab" data-m="brief">In brief</button><button role="tab" data-m="full">Full map</button></div>
    <div class="tm-simple">${SIMPLE}</div>`;
  const svg = host.querySelector('svg'), card = host.querySelector('.tm-card'), cv = host.querySelector('canvas');
  let L, P, world, cam = {x: 0, y: 0, k: 1, r: 0}, rest, sel = null, raf = 0, anim = null;

  function layout() {
    const r = host.getBoundingClientRect();
    L = r.width / Math.max(r.height, 1) < 0.85 ? LAY.tall : LAY.wide;
    P = L.p; draw();
    const k = Math.min(r.width / L.w, r.height / L.h) * 0.98;
    rest = {x: L.w / 2, y: L.h / 2, k, r: 0};
    if (!anim) { cam = {...rest}; apply(); }
  }
  function apply() {
    const r = host.getBoundingClientRect();
    world.setAttribute('transform', `translate(${r.width / 2} ${r.height / 2}) rotate(${cam.r}) scale(${cam.k}) translate(${-cam.x} ${-cam.y})`);
    stars.cam(cam);
  }
  function fly(to, dur = 1700, swirl = 4) {
    if (RM) { cam = {...to}; apply(); return Promise.resolve(); }
    const from = {...cam}, t0 = performance.now();
    cancelAnimationFrame(raf);
    return new Promise(res => {
      anim = true;
      const step = now => {
        const t = Math.min(1, (now - t0) / dur), e = -(Math.cos(Math.PI * t) - 1) / 2;
        const dip = Math.sin(Math.PI * t) * 0.12;           // pull back a little mid-flight, like a camera arcing over
        cam = {x: from.x + (to.x - from.x) * e, y: from.y + (to.y - from.y) * e,
               k: (from.k + (to.k - from.k) * e) * (1 - dip), r: from.r + (to.r - from.r) * e + Math.sin(Math.PI * t) * swirl};
        apply();
        if (t < 1) raf = requestAnimationFrame(step); else { anim = null; res(); }
      };
      raf = requestAnimationFrame(step);
    });
  }

  function draw() {
    svg.innerHTML = '';
    const r = host.getBoundingClientRect();
    svg.setAttribute('viewBox', `0 0 ${r.width} ${r.height}`);
    const defs = el('defs', {}, svg);
    defs.innerHTML = `<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#5fb39a"/></marker>
      <marker id="ahn" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#6b6f73"/></marker>
      <marker id="ahf" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#454b50"/></marker>
      <radialGradient id="glowg"><stop offset="0" stop-color="#5fb39a" stop-opacity=".35"/><stop offset="1" stop-color="#5fb39a" stop-opacity="0"/></radialGradient>
      <filter id="soft"><feGaussianBlur stdDeviation="6"/></filter>`;
    world = el('g', {class: 'tm-world'}, svg);
    // bands
    for (const [k, b] of Object.entries(L.bands)) {
      const g = el('g', {class: 'tm-band b-' + k}, world);
      el('rect', {x: b[0], y: b[1], width: b[2], height: b[3], rx: 18}, g);
      const t = el('text', {x: b[0] + 18, y: b[1] + 28, class: 'tm-bt'}, g); t.textContent = b[4];
      const s = el('text', {x: b[0] + 18, y: b[1] + 46, class: 'tm-bs'}, g); s.textContent = b[5];
    }
    const eg = el('g', {class: 'tm-edges'}, world), lg = el('g', {class: 'tm-labels'}, world), ng = el('g', {class: 'tm-nodes'}, world);
    const box = id => { const n = nodeById[id]; return n.big ? {r: L.bigR} : {w: L.nw, h: L.nh}; };
    const anchor = (id, tx, ty) => {        // point on a node's edge facing (tx, ty)
      const [x, y] = P[id], b = box(id), dx = tx - x, dy = ty - y, d = Math.hypot(dx, dy) || 1;
      if (b.r) return [x + dx / d * (b.r + 6), y + dy / d * (b.r + 6)];
      const s = Math.min((b.w / 2 + 6) / Math.abs(dx || 1e-6), (b.h / 2 + 6) / Math.abs(dy || 1e-6));
      return [x + dx * s, y + dy * s];
    };
    const mid = {};
    // hypothesis + feed edges first (so moderation can aim at their midpoints)
    for (const e of M.edges.filter(e => e.k !== 'mod')) {
      const [ax, ay] = P[e.a], [bx, by] = P[e.b];
      const via = L === LAY.wide && LAY.wideVia[e.id];
      const [x1, y1] = via ? anchor(e.a, via[0], via[1]) : anchor(e.a, bx, by), [x2, y2] = via ? anchor(e.b, via[0], via[1]) : anchor(e.b, ax, ay);
      const st = status(e);
      const cx = via ? via[0] : (x1 + x2) / 2, cy = via ? via[1] : (y1 + y2) / 2;
      const d = `M${x1} ${y1} Q${cx} ${cy} ${x2} ${y2}`;
      const g = el('g', {class: `tm-edge k-${e.k} st-${st}${e.med ? ' med' : ''}`, 'data-e': e.id || '', 'data-a': e.a, 'data-b': e.b}, eg);
      const mk = e.k === 'feed' ? 'url(#ahf)' : e.b === 'pr' ? (st === 'sig' ? 'url(#ah)' : 'url(#ahn)') : '';
      el('path', mk ? {d, class: 'line', 'marker-end': mk} : {d, class: 'line'}, g);
      if (e.k === 'hyp' && st === 'sig') el('path', {d, class: 'flow'}, g);
      if (e.id) {
        el('path', {d, class: 'hit'}, g);
        mid[e.id] = [(x1 + 2 * cx + x2) / 4, (y1 + 2 * cy + y2) / 4];
        chip(lg, e, mid[e.id], st);
      }
    }
    for (const e of M.edges.filter(e => e.k === 'mod')) {
      const [tx, ty] = mid[e.on];
      const [x1, y1] = anchor(e.a, tx, ty);
      const st = status(e);
      const g = el('g', {class: `tm-edge k-mod st-${st}`, 'data-e': e.id, 'data-a': e.a, 'data-b': edgeById[e.on].a + ',' + edgeById[e.on].b}, eg);
      const d = `M${x1} ${y1} L${tx} ${ty}`;
      el('path', {d, class: 'line', 'marker-end': st === 'sig' ? 'url(#ah)' : 'url(#ahn)'}, g);
      el('path', {d, class: 'hit'}, g);
      chip(lg, e, [x1 + (tx - x1) * 0.35, y1 + (ty - y1) * 0.35], st);
    }
    // nodes
    for (const n of M.nodes) {
      const [x, y] = P[n.id];
      const g = el('g', {class: `tm-node band-${n.band}${n.big ? ' big' : ''}${n.mod ? ' mod' : ''}`, 'data-n': n.id, tabindex: 0, role: 'button', 'aria-label': n.t, transform: `translate(${x} ${y})`}, ng);
      if (n.big) {
        el('circle', {r: L.bigR + 40, fill: 'url(#glowg)', class: 'halo'}, g);
        el('circle', {r: L.bigR + 16, class: 'orbit'}, g);
        const sat = el('g', {class: 'sat'}, g); el('circle', {cx: L.bigR + 16, cy: 0, r: 4}, sat);
        el('circle', {r: L.bigR, class: 'body'}, g);
        const lines = wrap(n.t, 13);
        lines.forEach((ln, i) => { const t = el('text', {y: (i - (lines.length - 1) / 2) * (L.fs + 3) - 6, class: 'tt'}, g); t.textContent = ln; });
        const s = el('text', {y: (lines.length / 2) * (L.fs + 3) + 6, class: 'ts'}, g); s.textContent = n.s;
      } else {
        el('rect', {x: -L.nw / 2, y: -L.nh / 2, width: L.nw, height: L.nh, rx: n.mod ? L.nh / 2 : 12, class: 'body'}, g);
        const lines = wrap(n.t, Math.floor(L.nw / (L.fs * 0.56)));
        const lh = L.fs + 2, top = -((lines.length - 1) * lh) / 2 - (n.s ? 7 : 0);
        lines.forEach((ln, i) => { const t = el('text', {y: top + i * lh + 5, class: 'tt'}, g); t.textContent = ln; });
        if (n.s) { const s = el('text', {y: top + (lines.length - 1) * lh + 23, class: 'ts'}, g); s.textContent = n.s; }
      }
    }
    if (sel) focusSel(sel, false);
  }
  function chip(parent, e, [x, y], st) {
    const label = e.h.map(c => M.hyp[c].code).join(' · ');
    const w = label.length * (L.ss * 0.62) + 16;
    const g = el('g', {class: `tm-chip st-${st}`, 'data-e': e.id, transform: `translate(${x} ${y})`, tabindex: 0, role: 'button', 'aria-label': 'Hypothesis ' + label}, parent);
    el('rect', {x: -w / 2, y: -12, width: w, height: 24, rx: 12}, g);
    const t = el('text', {y: 4.5}, g); t.textContent = label;
  }

  /* ---- selection, card ---- */
  function focusSel(s, flyTo = true) {
    sel = s;
    svg.classList.add('has-sel');
    svg.querySelectorAll('.on').forEach(x => x.classList.remove('on'));
    let cx, cy, k;
    const r = host.getBoundingClientRect(), base = Math.min(r.width / L.w, r.height / L.h);
    if (s.type === 'n') {
      svg.querySelector(`[data-n="${s.id}"]`).classList.add('on');
      svg.querySelectorAll('.tm-edge').forEach(g => { if (g.dataset.a === s.id || g.dataset.b.split(',').includes(s.id)) { g.classList.add('on'); svg.querySelectorAll(`[data-n="${g.dataset.a}"],[data-n="${g.dataset.b.split(',')[0]}"]`).forEach(n => n.classList.add('on2')); } });
      [cx, cy] = P[s.id]; k = base * 1.9;
      cardNode(nodeById[s.id]);
    } else {
      const e = edgeById[s.id];
      svg.querySelectorAll(`[data-e="${s.id}"]`).forEach(g => g.classList.add('on'));
      const ends = [e.a, ...(e.on ? [edgeById[e.on].a, edgeById[e.on].b] : [e.b])];
      ends.forEach(id => svg.querySelector(`[data-n="${id}"]`).classList.add('on'));
      const xs = ends.map(id => P[id][0]), ys = ends.map(id => P[id][1]);
      cx = (Math.min(...xs) + Math.max(...xs)) / 2; cy = (Math.min(...ys) + Math.max(...ys)) / 2;
      const span = Math.max(Math.max(...xs) - Math.min(...xs) + L.nw, (Math.max(...ys) - Math.min(...ys) + L.nh * 2) * (r.width / r.height));
      k = Math.min(base * 1.9, (r.width * 0.62) / span);
      cardEdge(e);
    }
    // leave room for the card: on wide screens it sits right, on phones at the bottom
    const wideCard = r.width > 700;
    const off = wideCard ? {x: (r.width * 0.17) / k, y: 0} : {x: 0, y: (r.height * 0.2) / k};
    card.hidden = true;
    if (flyTo) fly({x: cx + off.x, y: cy + off.y, k, r: 0}).then(() => { if (sel === s) { card.hidden = false; card.scrollTop = 0; } }); else card.hidden = false;
  }
  function clearSel() {
    sel = null; svg.classList.remove('has-sel');
    svg.querySelectorAll('.on,.on2').forEach(x => x.classList.remove('on', 'on2'));
    card.hidden = true; fly(rest, 1500, -3);
  }
  function links(ls) { return '<ul class="tm-links">' + ls.map(l => `<li><a href="${href(l)}">${esc(l.t)}</a></li>`).join('') + '</ul>'; }
  const bandName = {lit: 'Literature', core: 'The model', study: 'The research'};
  function cardNode(n) {
    const related = M.edges.filter(e => e.id && (e.a === n.id || e.b === n.id || (e.on && [edgeById[e.on].a, edgeById[e.on].b].includes(n.id))));
    card.innerHTML = `<button class="tm-x" aria-label="Close">×</button><div class="tm-k">${bandName[n.band]}</div><h3>${esc(n.t)}</h3><div class="tm-s">${esc(n.s)}</div>
      <div class="tm-h">Where it's covered</div>${links(n.links)}
      ${related.length ? '<div class="tm-h">Hypotheses</div><div class="tm-chips">' + related.map(e => `<button data-goto="${e.id}" class="st-${status(e)}">${e.h.map(c => esc(M.hyp[c].code)).join(' · ')}</button>`).join('') + '</div>' : ''}`;
  }
  function res(s, r) {
    const name = s === 'AR' ? 'Academic researchers' : 'Crowd-workers';
    if (!r) return `<div class="tm-res na"><b>${name}</b><span class="tag">Not tested in this sample</span></div>`;
    return `<div class="tm-res ${r.sig ? 'sig' : 'ns'}"><b>${name}</b><span class="tag">${r.sig ? 'Significant' : 'Not significant'}</span>
      <ul>${r.reg.map(x => `<li>${esc(x)}</li>`).join('')}</ul>${r.cor && r.cor.length ? '<div class="cor">Correlations</div><ul>' + r.cor.map(x => `<li>${esc(x)}</li>`).join('') + '</ul>' : ''}</div>`;
  }
  function cardEdge(e) {
    card.innerHTML = `<button class="tm-x" aria-label="Close">×</button>` + e.h.map(c => {
      const h = M.hyp[c];
      return `<div class="tm-k">${c === 'HCI-TP' ? 'Correlation' : 'Hypothesis ' + esc(h.code)}</div><h3>${esc(h.stmt)}</h3>${res('AR', h.res.AR)}${res('CW', h.res.CW)}
        <div class="tm-h">Read more</div>${links(h.links.map(l => ({...l, t: l.t.replace(/^(\d+(?:\.\d+)*)\s.*/, (m, n) => n + ' · ' + (n.startsWith('3') ? 'Method' : n.startsWith('5.2') ? 'Results, academic researchers' : n.startsWith('5.3') ? 'Results, crowd-workers' : 'Discussion'))})))}`;
    }).join('<hr>') + `<p class="tm-src">Results as summarised in <a href="${href({f: '06-results-discussion', id: 'table-63'})}">Table 63</a> and Chapter 5.</p>`;
  }

  /* ---- input ---- */
  svg.addEventListener('click', ev => {
    if (moved) return;
    const n = ev.target.closest('[data-n]'), e = ev.target.closest('[data-e]');
    if (n) focusSel({type: 'n', id: n.dataset.n});
    else if (e && e.dataset.e) focusSel({type: 'e', id: e.dataset.e});
    else if (sel) clearSel();
  });
  svg.addEventListener('keydown', ev => {
    if (ev.key !== 'Enter' && ev.key !== ' ') return;
    const n = ev.target.closest('[data-n]'), e = ev.target.closest('[data-e]');
    if (n) { ev.preventDefault(); focusSel({type: 'n', id: n.dataset.n}); } else if (e) { ev.preventDefault(); focusSel({type: 'e', id: e.dataset.e}); }
  });
  card.addEventListener('click', ev => {
    if (ev.target.closest('.tm-x')) clearSel();
    const g = ev.target.closest('[data-goto]'); if (g) focusSel({type: 'e', id: g.dataset.goto});
    if (ev.target.closest('a') && opts.onNavigate) opts.onNavigate();
  });
  host.querySelector('.tm-ctrl').addEventListener('click', ev => {
    const b = ev.target.closest('button'); if (!b) return;
    if (b.dataset.z === 'home') { if (sel) clearSel(); else fly(rest, 700, 4); }
    else fly({...cam, r: 0, k: cam.k * (b.dataset.z === 'in' ? 1.35 : 1 / 1.35)}, 380, 0);
  });
  // drag to pan, pinch / wheel to zoom
  let pts = new Map(), moved = false, last = null;
  svg.addEventListener('pointerdown', ev => { pts.set(ev.pointerId, [ev.clientX, ev.clientY]); moved = false; last = null; });
  addEventListener('pointerup', ev => { pts.delete(ev.pointerId); last = null; setTimeout(() => (moved = false), 0); });
  svg.addEventListener('pointermove', ev => {
    if (!pts.has(ev.pointerId)) return;
    const prev = pts.get(ev.pointerId); pts.set(ev.pointerId, [ev.clientX, ev.clientY]);
    if (pts.size === 1) {
      const dx = ev.clientX - prev[0], dy = ev.clientY - prev[1];
      if (Math.abs(dx) + Math.abs(dy) > 2) moved = true;
      if (moved) { cancelAnimationFrame(raf); anim = null; cam.x -= dx / cam.k; cam.y -= dy / cam.k; apply(); svg.setPointerCapture(ev.pointerId); }
    } else if (pts.size === 2) {
      const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
      if (last) { cam.k = Math.max(rest.k * 0.6, Math.min(rest.k * 5, cam.k * d / last)); apply(); moved = true; }
      last = d;
    }
  });
  svg.addEventListener('wheel', ev => {
    if (!opts.overlay && !ev.ctrlKey && !ev.metaKey) return;
    ev.preventDefault(); cancelAnimationFrame(raf); anim = null;
    cam.k = Math.max(rest.k * 0.6, Math.min(rest.k * 5, cam.k * Math.exp(-ev.deltaY * 0.0016))); apply();
  }, {passive: false});
  svg.style.touchAction = 'none';

  /* ---- starfield ---- */
  const stars = (() => {
    const ctx = cv.getContext('2d'); let W, H, S = [], c = {x: 0, y: 0, k: 1}, t0 = performance.now(), id = 0;
    function size() { const r = host.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2); W = r.width; H = r.height; cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      S = Array.from({length: Math.round(W * H / 5200)}, () => ({x: Math.random() * W * 1.4, y: Math.random() * H * 1.4, z: .2 + Math.random() * .8, p: Math.random() * 6.3, g: Math.random() < .12})); }
    function frame(now) {
      ctx.clearRect(0, 0, W, H);
      const dark = document.documentElement.getAttribute('data-theme') === 'dark';
      for (const s of S) {
        const px = ((s.x - c.x * s.z * 0.12) % (W * 1.4) + W * 1.4) % (W * 1.4) - W * .2, py = ((s.y - c.y * s.z * 0.12) % (H * 1.4) + H * 1.4) % (H * 1.4) - H * .2;
        const tw = RM ? .7 : .55 + .45 * Math.sin(now / 900 * s.z + s.p);
        ctx.globalAlpha = tw * (dark ? .85 : .5) * s.z;
        ctx.fillStyle = s.g ? '#5fb39a' : (dark ? '#e8e6e1' : '#8e8b84');
        ctx.beginPath(); ctx.arc(px, py, s.z * (s.g ? 1.5 : 1.1), 0, 6.3); ctx.fill();
      }
      if (!RM && host.isConnected) id = requestAnimationFrame(frame);
    }
    size(); id = requestAnimationFrame(frame);
    return {cam: v => { c = v; if (RM) frame(performance.now()); }, size};
  })();

  /* in brief / full map */
  let mode = 'brief'; try { mode = sessionStorage.getItem('tm-mode') || 'brief'; } catch (e) {}
  const setMode = m => {
    mode = m; host.dataset.mode = m; try { sessionStorage.setItem('tm-mode', m); } catch (e) {}
    host.querySelectorAll('.tm-mode button').forEach(b => b.setAttribute('aria-selected', b.dataset.m === m));
    if (m === 'full') { layout(); if (!RM) { cam = {...rest, k: rest.k * .55, r: -14}; apply(); fly(rest, 1700, 0); } }
  };
  host.querySelector('.tm-mode').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setMode(b.dataset.m); });
  host.querySelector('.tm-simple').addEventListener('click', e => { const b = e.target.closest('[data-full]'); if (b) setMode('full'); if (e.target.closest('a') && opts.onNavigate) opts.onNavigate(); });
  setMode(mode);
  layout();
  new ResizeObserver(() => { stars.size(); layout(); }).observe(host);
  // arrival: spiral in from far away
  if (!RM && opts.intro !== false && mode === 'full') { cam = {x: rest.x - 120, y: rest.y + 80, k: rest.k * 0.45, r: -24}; apply(); host.classList.add('intro'); setTimeout(() => fly(rest, 1600, 0).then(() => host.classList.remove('intro')), 60); }
  return {clear: () => sel && clearSel(), refresh: layout};
}

/* home page */
const home = document.getElementById('thesis-map');
if (home) build(home);

/* overlay from anywhere */
const btn = document.getElementById('map-btn');
let ov = null;
function openMap() {
  if (!ov) {
    ov = document.createElement('div'); ov.className = 'tm-overlay'; ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-label', 'Thesis map');
    ov.innerHTML = '<div class="tm-ovhost"></div><button class="tm-close" aria-label="Close map">×</button>';
    document.body.append(ov);
    ov.querySelector('.tm-close').addEventListener('click', closeMap);
    requestAnimationFrame(() => { ov.classList.add('open'); build(ov.querySelector('.tm-ovhost'), {overlay: true, onNavigate: closeMap}); });
  } else ov.classList.add('open');
  document.documentElement.classList.add('tm-lock');
}
function closeMap() { if (ov) ov.classList.remove('open'); document.documentElement.classList.remove('tm-lock'); }
if (btn) btn.addEventListener('click', () => (home ? home.scrollIntoView({behavior: 'smooth'}) : openMap()));
addEventListener('keydown', e => { if (e.key === 'Escape' && ov && ov.classList.contains('open')) closeMap(); });
}
