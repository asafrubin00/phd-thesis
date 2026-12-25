{ /* Opening scene on the home page: the 1,082 people in the study's three samples (30 elite scientists interviewed,
     457 academic researchers and 595 crowd workers surveyed) drift in as a
     scattered crowd, then pull together into one rotating sphere, a "collective nervous system".
     Shown on the first visit (and at index.html#intro). Drag to turn it; Enter or Esc to go in. */
  const home = document.getElementById('thesis-map');
  const KEY = 'thesis-intro-seen';
  let seen = false;
  try { seen = localStorage.getItem(KEY) === '1'; } catch (e) {}
  if (home && (!seen || location.hash === '#intro')) start();

  function start() {
    let calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const ov = document.createElement('div');
    ov.className = 'intro-ov';
    ov.setAttribute('role', 'dialog');
    ov.setAttribute('aria-modal', 'true');
    ov.setAttribute('aria-label', 'Introduction');
    ov.innerHTML = `<canvas class="intro-cv" aria-hidden="true"></canvas>
      <div class="intro-txt">
        <p class="intro-k">PhD thesis · University of the Witwatersrand · 2018</p>
        <h1 class="intro-h">Knowledge Management Determinants of Breakthrough Research Productivity</h1>
        <p class="intro-l">What happens when billions of brains around the world plug into the same problem?</p>
        <p class="intro-leg"><span><i class="e"></i>30 elite scientists</span><span><i class="a"></i>457 academic researchers</span><span><i class="b"></i>595 online crowd workers</span></p>
        <button class="intro-go" type="button">Enter the thesis</button>
      </div>
      <button class="intro-skip" type="button">Skip</button>
      ${calm ? '<button class="intro-play" type="button">Play the animation</button>' : ''}
      <p class="intro-hint">Drag to turn the crowd</p>`;
    document.body.appendChild(ov);
    document.documentElement.classList.add('tm-lock');
    const cv = ov.querySelector('canvas'), ctx = cv.getContext('2d');

    // Points: target positions on a sphere (Fibonacci spiral), start positions in a wide loose cloud.
    const NE = 30, NA = 457, NB = 595, N = NE + NA + NB, P = [];
    const rnd = (a, b) => a + Math.random() * (b - a);
    for (let i = 0; i < N; i++) {
      const y = 1 - (i + .5) / N * 2, r = Math.sqrt(1 - y * y), th = i * 2.399963;
      P.push({ tx: Math.cos(th) * r, ty: y, tz: Math.sin(th) * r,
               sx: rnd(-3.2, 3.2), sy: rnd(-2, 2), sz: rnd(-2.4, 2.4),
               a: 0, d: rnd(0, .5), s: rnd(.7, 1.3) });
    }
    // kind: 0 crowd worker, 1 academic researcher, 2 elite scientist. Shuffled so the groups mix across the sphere.
    const kind = new Uint8Array(N); for (let i = 0; i < NA; i++) kind[i] = 1; for (let i = NA; i < NA + NE; i++) kind[i] = 2;
    for (let i = N - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [kind[i], kind[j]] = [kind[j], kind[i]]; }
    // Each point links to its two nearest sphere neighbours (found once, on the target shape).
    const links = [];
    for (let i = 0; i < N; i++) {
      let b1 = -1, b2 = -1, d1 = 9, d2 = 9;
      for (let j = Math.max(0, i - 60); j < Math.min(N, i + 60); j++) {
        if (j === i) continue;
        const d = (P[i].tx - P[j].tx) ** 2 + (P[i].ty - P[j].ty) ** 2 + (P[i].tz - P[j].tz) ** 2;
        if (d < d1) { d2 = d1; b2 = b1; d1 = d; b1 = j; } else if (d < d2) { d2 = d; b2 = j; }
      }
      if (b1 > i) links.push(i, b1);
      if (b2 > i && i % 2 === 0) links.push(i, b2);
    }

    let W = 0, H = 0, R = 0, dpr = 1, ready = false;
    const size = () => {
      dpr = Math.min(devicePixelRatio || 1, 2);
      W = ov.clientWidth; H = ov.clientHeight;
      cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + 'px'; cv.style.height = H + 'px';
      R = Math.min(W * .34, H * .36, 330);
      if (calm && ready) frame(performance.now()); // resizing clears the canvas; with no loop running, redraw it
    };
    size();
    const ro = new ResizeObserver(size); ro.observe(ov);

    let rotY = 0, rotX = -.25, vY = .0022, drag = null, raf = 0;
    let t0 = performance.now();
    const ease = t => t < 0 ? 0 : t > 1 ? 1 : 1 - Math.pow(1 - t, 3);
    const proj = new Float32Array(N * 3);

    function frame(now) {
      const t = calm ? 99 : (now - t0) / 1000;
      if (!drag) rotY += vY;
      const cy = Math.cos(rotY), sy = Math.sin(rotY), cx = Math.cos(rotX), sx = Math.sin(rotX);
      const cxp = W * (W > 820 ? .66 : .5), cyp = H * (W > 820 ? .5 : .38);
      for (let i = 0; i < N; i++) {
        const p = P[i], k = ease((t - .3 - p.d) / 2.4);
        let x = p.sx + (p.tx - p.sx) * k, y = p.sy + (p.ty - p.sy) * k, z = p.sz + (p.tz - p.sz) * k;
        const x1 = x * cy - z * sy, z1 = x * sy + z * cy;
        const y1 = y * cx - z1 * sx, z2 = y * sx + z1 * cx;
        const f = 2.6 / (2.6 + z2);
        proj[i * 3] = cxp + x1 * R * f; proj[i * 3 + 1] = cyp + y1 * R * f; proj[i * 3 + 2] = z2;
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, W, H);
      const linkA = ease((t - 2.2) / 1.2) * .22;
      if (linkA > 0) {
        ctx.strokeStyle = `rgba(95,179,154,${linkA})`; ctx.lineWidth = .7; ctx.beginPath();
        for (let i = 0; i < links.length; i += 2) {
          const a = links[i] * 3, b = links[i + 1] * 3;
          if (proj[a + 2] > .35 && proj[b + 2] > .35) continue; // keep the far side quiet
          ctx.moveTo(proj[a], proj[a + 1]); ctx.lineTo(proj[b], proj[b + 1]);
        }
        ctx.stroke();
      }
      for (let i = 0; i < N; i++) {
        const z = proj[i * 3 + 2], depth = (1 - z) / 2, al = ease((t - P[i].d) / .8) * (.28 + depth * .72);
        const kd = kind[i];
        ctx.fillStyle = kd === 2 ? `rgba(226,186,112,${Math.min(1, al * 1.15)})` : kd ? `rgba(95,179,154,${al})` : `rgba(232,230,225,${al * .8})`;
        const r = (kd === 2 ? 3 : kd ? 1.9 : 1.5) * (kd === 2 ? 1 : P[i].s) * (.7 + depth * .7);
        if (kd === 2) { ctx.save(); ctx.shadowColor = `rgba(226,186,112,${al * .9})`; ctx.shadowBlur = 10; }
        ctx.beginPath(); ctx.arc(proj[i * 3], proj[i * 3 + 1], r, 0, 6.2832); ctx.fill();
        if (kd === 2) ctx.restore();
      }
      if (!calm) raf = requestAnimationFrame(frame);
    }
    raf = requestAnimationFrame(frame);
    ready = true;

    cv.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, ry: rotY, rx: rotX }; cv.setPointerCapture(e.pointerId); });
    cv.addEventListener('pointermove', e => {
      if (!drag) return;
      rotY = drag.ry + (e.clientX - drag.x) * .006;
      rotX = Math.max(-1.2, Math.min(1.2, drag.rx + (e.clientY - drag.y) * .006));
      if (calm) frame(performance.now());
    });
    cv.addEventListener('pointerup', () => { drag = null; });

    // Reduced-motion devices get the finished sphere, still; this button plays the full scene on request.
    const play = ov.querySelector('.intro-play');
    if (play) play.addEventListener('click', () => {
      calm = false; t0 = performance.now(); play.remove();
      cancelAnimationFrame(raf); raf = requestAnimationFrame(frame);
    });

    const go = ov.querySelector('.intro-go');
    const close = () => {
      try { localStorage.setItem(KEY, '1'); } catch (e) {}
      ov.classList.add('out');
      document.documentElement.classList.remove('tm-lock');
      document.removeEventListener('keydown', key);
      if (location.hash === '#intro') history.replaceState(null, '', location.pathname);
      setTimeout(() => { cancelAnimationFrame(raf); ro.disconnect(); ov.remove(); }, calm ? 0 : 650);
    };
    const key = e => { if (e.key === 'Escape' || e.key === 'Enter') { e.preventDefault(); close(); } };
    document.addEventListener('keydown', key);
    go.addEventListener('click', close);
    ov.querySelector('.intro-skip').addEventListener('click', close);
  }
}
{ /* home: a quiet link to replay the opening scene */
  const home = document.getElementById('thesis-map');
  if (home) {
    const a = document.createElement('a');
    a.className = 'intro-replay'; a.href = '#intro'; a.textContent = 'Replay intro';
    home.appendChild(a);
    addEventListener('hashchange', () => { if (location.hash === '#intro' && !document.querySelector('.intro-ov')) location.reload(); });
  }
}
