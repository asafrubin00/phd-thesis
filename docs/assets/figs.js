{ /* network figures: hover or tap a box to light up its links */
  document.querySelectorAll('svg.fg-int').forEach(svg => {
    const edges = [...svg.querySelectorAll('.fg-ln[data-a]')];
    let pinned = null;
    const show = name => {
      svg.classList.toggle('hl', !!name);
      svg.querySelectorAll('.on').forEach(x => x.classList.remove('on'));
      if (!name) return;
      const linked = new Set([name]);
      edges.forEach(e => { if (e.dataset.a === name || e.dataset.b === name) { e.classList.add('on'); linked.add(e.dataset.a); linked.add(e.dataset.b); } });
      svg.querySelectorAll('.fg-node[data-n]').forEach(n => { if (linked.has(n.dataset.n)) n.classList.add('on'); });
    };
    svg.addEventListener('mouseover', e => { if (pinned) return; const n = e.target.closest('.fg-node[data-n]'); show(n ? n.dataset.n : null); });
    svg.addEventListener('mouseleave', () => { if (!pinned) show(null); });
    svg.addEventListener('click', e => { const n = e.target.closest('.fg-node[data-n]'); pinned = n && pinned !== n.dataset.n ? n.dataset.n : null; show(pinned); });
    svg.addEventListener('focusin', e => { const n = e.target.closest('.fg-node[data-n]'); if (n) show(n.dataset.n); });
  });
}
{ /* moderation plots: click a legend entry to hide/show that group */
  document.querySelectorAll('svg.fg').forEach(svg => {
    svg.querySelectorAll('.fg-leg').forEach(l => {
      const t = () => { l.classList.toggle('off'); svg.querySelectorAll(`.ser[data-s="${l.dataset.s}"]`).forEach(s => s.classList.toggle('off')); };
      l.addEventListener('click', t); l.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); t(); } });
    });
  });
}

/* ---------- animated figures: play once when scrolled into view, with a replay button ---------- */
{
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const sleep = ms => new Promise(r => setTimeout(r, ms));
function drawOn(el, dur, delay = 0) {            // reveal a line by "drawing" it
  const L = el.getTotalLength ? el.getTotalLength() : 0; if (!L) return;
  el.style.strokeDasharray = L; el.style.strokeDashoffset = L;
  const mk = el.getAttribute('marker-end') || el.dataset.mk; if (mk) { el.dataset.mk = mk; el.removeAttribute('marker-end'); }
  el.animate([{strokeDashoffset: L}, {strokeDashoffset: 0}], {duration: dur, delay, easing: 'cubic-bezier(.45,.05,.25,1)', fill: 'both'})
    .onfinish = () => { if (mk) el.setAttribute('marker-end', mk); };
}
function pop(el, delay = 0, dur = 650) {
  el.style.transformBox = 'fill-box'; el.style.transformOrigin = 'center';
  el.animate([{transform: 'translateX(-26px) scale(.2)', opacity: 0}, {transform: 'translateX(4px) scale(1.15)', opacity: 1, offset: .7}, {transform: 'none', opacity: 1}],
             {duration: dur, delay, easing: 'cubic-bezier(.3,1.4,.5,1)', fill: 'both'});
}
function bubble(fig, svg, x, y, text, delay, life) {
  const vb = svg.viewBox.baseVal, b = document.createElement('div');
  b.className = 'fig-bubble'; b.textContent = text;
  const r = svg.getBoundingClientRect(), fr = fig.getBoundingClientRect();
  b.style.left = (r.left - fr.left + x / vb.width * r.width) + 'px'; b.style.top = (r.top - fr.top + y / vb.height * r.height) + 'px';
  fig.append(b);
  b.animate([{opacity: 0, transform: 'translate(-50%,-80%) scale(.9)'}, {opacity: 1, transform: 'translate(-50%,-100%) scale(1)'}], {duration: 450, delay, fill: 'both', easing: 'cubic-bezier(.2,.8,.2,1)'});
  b.animate([{opacity: 1}, {opacity: 0}], {duration: 500, delay: delay + life, fill: 'forwards'}).onfinish = () => b.remove();
}

const PLAYERS = {
  /* Figure 6: projects roll through the funnel; captions tell the story */
  6: (fig, svg) => {
    const dots = [...svg.querySelectorAll('circle.dot')], arrows = [...svg.querySelectorAll('path.fg-ln.gold')];
    const cx = el => +el.getAttribute('cx') || el.getBBox().x, cy = el => +el.getAttribute('cy') || el.getBBox().y;
    const panel = (lo, hi, t0, span) => {
      const its = [...dots.map(d => ({el: d, x: cx(d), y: cy(d), k: 'd'})), ...arrows.map(a => { const b = a.getBBox(); return {el: a, x: b.x, y: b.y + b.height / 2, k: 'a'}; })]
        .filter(o => o.y > lo && o.y < hi).sort((a, b) => a.x - b.x);
      const xmin = its[0].x, xmax = its[its.length - 1].x;
      its.forEach(o => { const d = t0 + (o.x - xmin) / (xmax - xmin) * span; o.k === 'd' ? pop(o.el, d) : drawOn(o.el, 420, d); });
    };
    dots.forEach(d => (d.style.opacity = 0)); arrows.forEach(a => (a.style.opacity = 1));
    panel(0, 540, 300, 3600); panel(555, 1080, 5200, 3800);
    const B = [[230, 150, 'Closed model: the firm runs every step itself, from idea to market', 200, 2000],
               [330, 470, 'Projects narrow through a funnel, and many are dropped', 1700, 2000],
               [700, 240, 'Only the survivors reach the firm’s own market', 3200, 2100],
               [300, 610, 'Open model: knowledge and projects also flow in from outside', 5000, 2100],
               [430, 1010, 'Spill-overs become opportunities, spun off outside the firm', 6700, 2100],
               [720, 790, 'Ideas reach the firm’s market, and new ones', 8300, 2300]];
    B.forEach(([x, y, t, d, l]) => bubble(fig, svg, x, y, t, d, l));
    return 10800;
  },
  /* Figure 3: the performance line is drawn over time */
  3: (fig, svg) => { svg.querySelectorAll('.fg-ln.accent').forEach(p => drawOn(p, 4200, 200));
    bubble(fig, svg, 450, 560, 'Long stretches of incremental improvement…', 600, 1700); bubble(fig, svg, 600, 180, '…punctuated by radical innovation', 2300, 2200); return 4800; },
  /* Figures 4 and 5: curves draw in sequence */
  4: (fig, svg) => { svg.querySelectorAll('.accent').forEach(p => drawOn(p, 2600, 200)); return 3000; },
  5: (fig, svg) => { [...svg.querySelectorAll('.accent')].forEach((p, i) => drawOn(p, 1100, 200 + i * 700)); return 3600; },
  /* Figure 7: the market grows year by year */
  7: (fig, svg) => { [...svg.querySelectorAll('circle.bubble')].forEach((c, i) => pop(c, 200 + i * 700, 900)); return 3400; },
  /* Figure 12: the two spectrums sweep across */
  12: (fig, svg) => { svg.querySelectorAll('.fg-ln.gold').forEach((p, i) => drawOn(p, 1800, 200 + i * 900)); return 3200; },
};

document.querySelectorAll('figure.fig-svg').forEach(fig => {
  const n = +fig.dataset.fig, play = PLAYERS[n]; if (!play) return;
  const svg = fig.querySelector('svg');
  fig.classList.add('anim');
  const btn = document.createElement('button'); btn.className = 'fig-replay'; btn.type = 'button';
  const label = t => '<svg viewBox="0 0 24 24" width="13" height="13" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v4h4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>' + t;
  btn.innerHTML = label(RM ? 'Play animation' : 'Replay');
  fig.append(btn);
  let busy = false;
  const run = async () => {
    if (busy) return; busy = true; btn.disabled = true;
    svg.getAnimations({subtree: true}).forEach(a => a.cancel());
    fig.querySelectorAll('.fig-bubble').forEach(b => b.remove());
    const dur = play(fig, svg); await sleep(dur); busy = false; btn.disabled = false; btn.innerHTML = label('Replay');
  };
  btn.addEventListener('click', run);
  if (RM) return;                       // reduced-motion devices: no autoplay, but the button still plays it
  // start once a good chunk of the figure (or of the screen, for tall figures) is visible
  const io = new IntersectionObserver(es => {
    const e = es[0]; if (!e.isIntersecting) return;
    if (e.intersectionRect.height >= Math.min(e.boundingClientRect.height * .4, innerHeight * .4)) { io.disconnect(); run(); }
  }, {threshold: [0, .1, .2, .3, .4, .5, .6]});
  io.observe(fig);
});
}
{ /* figures draw themselves in as they scroll into view: lines trace, boxes and labels fade up */
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!calm && 'IntersectionObserver' in window) {
    const figs = [...document.querySelectorAll('.fig-svg:not(.anim)')];
    figs.forEach(f => {
      f.classList.add('pre');
      f.querySelectorAll('.fg-ln,.fg-sl,.fg-arc,.fg-axis').forEach(p => {
        if (getComputedStyle(p).strokeDasharray !== 'none' || !p.getTotalLength) return;
        try { const L = Math.ceil(p.getTotalLength()); if (L > 0) { p.style.setProperty('--len', L); p.classList.add('draw'); } } catch (e) {}
      });
      f.querySelectorAll('.fg-node,.fg-box,.fg-pt,.fg-dot').forEach((n, i) => n.style.setProperty('--dl', Math.min(i * 25, 700) + 'ms'));
    });
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { threshold: .2 });
    figs.forEach(f => io.observe(f));
  }
}
