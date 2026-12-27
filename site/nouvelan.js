/* Nouvel An : fusées au-dessus du Sergent (ouverture), neige et confettis dorés sur toute la page.
   Rien si l'utilisateur limite les animations. Tout s'arrête à la fin de l'offre (data-fin). */
(() => {
  const racine = document.documentElement;
  const fin = Date.parse(document.currentScript.dataset.fin);
  const calme = matchMedia("(prefers-reduced-motion: reduce)");
  let actif = true;
  const terminer = () => { actif = false; racine.className = "nv-fini"; document.querySelectorAll(".neige, .fusees").forEach((c) => c.remove()); };
  const reste = fin - Date.now();
  if (reste <= 0) { terminer(); return; }
  if (reste < 2e9) setTimeout(terminer, reste);
  if (calme.matches) return;
  const lecture = document.body.classList.contains("page-guide");
  const H2 = Math.PI * 2, hasard = (a, b) => a + Math.random() * (b - a);

  // Un canvas qui ne tourne que lorsqu'il est visible.
  function toile(classe, parent, taille, dessiner) {
    const c = document.createElement("canvas"), ctx = c.getContext("2d");
    c.className = classe; c.setAttribute("aria-hidden", "true"); parent.appendChild(c);
    let L = 0, H = 0, avant = 0, tourne = false, visible = true;
    const mesurer = () => {
      const r = c.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2);
      L = r.width; H = r.height; c.width = Math.round(L * dpr); c.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); taille(L, H);
    };
    const image = (t) => {
      if (!tourne || !actif) return;
      const dt = avant ? Math.min(0.05, (t - avant) / 1000) : 0.016; avant = t;
      ctx.clearRect(0, 0, L, H); dessiner(ctx, dt, L, H); requestAnimationFrame(image);
    };
    const regler = () => {
      const doit = visible && !document.hidden && actif;
      if (doit && !tourne) { tourne = true; avant = 0; requestAnimationFrame(image); } else if (!doit) tourne = false;
    };
    mesurer(); regler();
    addEventListener("resize", mesurer);
    document.addEventListener("visibilitychange", regler);
    if (window.IntersectionObserver) new IntersectionObserver((e) => { visible = e[0].isIntersecting; regler(); }).observe(c);
    calme.addEventListener?.("change", () => { if (calme.matches) { tourne = false; c.remove(); } });
  }

  function neige() {
    const OR = ["#e9c053", "#f6dc8c", "#c98f1e", "#c1121f"];
    let p = [], Lp = 0, Hp = 0;
    const neuf = (partout) => {
      const confetti = Math.random() < 0.3, r = confetti ? hasard(2.4, 4.4) : Math.random() ** 2 * 2.3 + 0.7;
      return { confetti, r, x: Math.random() * Lp, y: partout ? Math.random() * Hp : -hasard(8, 48), v: confetti ? hasard(30, 58) : 16 + r * 13 + hasard(0, 12),
        a: hasard(0, H2), f: confetti ? hasard(1.6, 3.4) : hasard(0.5, 1.5), o: (lecture ? 0.25 : 0.4) + Math.random() * 0.4, c: OR[Math.random() * OR.length | 0] };
    };
    toile("neige", document.body, (L, H) => {
      Lp = L; Hp = H;
      let n = L < 700 ? 40 : L < 1200 ? 62 : 90; if (lecture) n = Math.round(n * 0.4);
      while (p.length < n) p.push(neuf(true)); p.length = n;
    }, (g, dt, L, H) => {
      for (const f of p) {
        f.a += f.f * dt; f.y += f.v * dt; f.x += Math.sin(f.a) * 14 * dt + 6 * dt;
        if (f.y > H + 8) Object.assign(f, neuf(false)); if (f.x > L + 8) f.x = -8;
        g.globalAlpha = f.o;
        if (f.confetti) { g.save(); g.translate(f.x, f.y); g.rotate(f.a); g.scale(1, Math.cos(f.a * 1.7)); g.fillStyle = f.c; g.fillRect(-f.r, -f.r * 0.6, f.r * 2, f.r * 1.2); g.restore(); }
        else { g.fillStyle = "#fff"; g.beginPath(); g.arc(f.x, f.y, f.r, 0, H2); g.fill(); }
      }
      g.globalAlpha = 1;
    });
  }

  function fusees(ouverture) {
    const TEINTES = [[255, 196, 92], [255, 226, 150], [255, 92, 70], [255, 170, 60]];
    const tirs = []; let attente = 0.4, n = 0;
    toile("fusees", ouverture, () => {}, (g, dt, L, H) => {
      const large = L >= 1200, ciel = Math.min(H, large ? 900 : L * 0.62);
      if ((attente -= dt) <= 0) {
        attente = n++ % 4 === 3 ? 0.35 : hasard(1.5, 2.6);
        const x = large ? L * (Math.random() < 0.6 ? hasard(0.3, 0.5) : hasard(0.86, 0.97)) : L * (Math.random() < 0.5 ? hasard(0.06, 0.26) : hasard(0.74, 0.94));
        tirs.push({ x, y: ciel * 0.95, but: ciel * hasard(0.14, 0.4), t: 0, c: TEINTES[Math.random() * 4 | 0], grains: null, k: large ? 1 : 0.62, d: hasard(-14, 14) });
      }
      g.lineCap = "round";
      for (let i = tirs.length - 1; i >= 0; i--) {
        const s = tirs[i], rgb = s.c.join(","); s.t += dt;
        if (!s.grains) {
          const u = Math.min(1, s.t / 0.95), e = 1 - (1 - u) ** 2, y = s.y + (s.but - s.y) * e, y0 = y + 60 * s.k * (1 - u) + 6;
          const d = g.createLinearGradient(0, y0, 0, y); d.addColorStop(0, `rgba(${rgb},0)`); d.addColorStop(1, `rgba(${rgb},.9)`);
          g.strokeStyle = d; g.lineWidth = 2; g.beginPath(); g.moveTo(s.x + s.d * u, y0); g.lineTo(s.x + s.d * u, y); g.stroke();
          if (u === 1) { s.t = 0; s.x += s.d; s.grains = Array.from({ length: 64 }, () => { const a = hasard(0, H2), v = hasard(0.35, 1) ** 0.5 * 175 * s.k; return [Math.cos(a) * v, Math.sin(a) * v, hasard(1.1, 1.9), hasard(0.9, 1.9)]; }); }
          continue;
        }
        if (s.t > 2) { tirs.splice(i, 1); continue; }
        const eclat = Math.max(0, 1 - s.t / 0.35);
        const h = g.createRadialGradient(s.x, s.but, 0, s.x, s.but, 190 * s.k); h.addColorStop(0, `rgba(${rgb},${0.1 + eclat * 0.45})`); h.addColorStop(1, `rgba(${rgb},0)`);
        g.globalAlpha = Math.max(0, 1 - s.t / 1.6); g.fillStyle = h; g.fillRect(s.x - 200, s.but - 200, 400, 400);
        const pos = (p, t) => { const q = (1 - Math.exp(-2.3 * t)) / 2.3 * 1.9; return [s.x + p[0] * q, s.but + p[1] * q + 26 * t * t * s.k]; };
        for (const p of s.grains) {
          const v = 1 - s.t / p[3]; if (v <= 0) continue;
          const [x, y] = pos(p, s.t), [x0, y0] = pos(p, Math.max(0, s.t - 0.11));
          g.globalAlpha = v * (s.t > 0.8 ? 0.55 + 0.45 * Math.sin(s.t * 40 + p[0]) : 1); g.strokeStyle = `rgb(${rgb})`; g.lineWidth = p[2];
          g.beginPath(); g.moveTo(x0, y0); g.lineTo(x, y); g.stroke();
        }
        g.globalAlpha = 1;
      }
    });
  }

  const demarrer = () => { if (!actif) return; neige(); const o = document.querySelector(".ouverture"); if (o) fusees(o); };
  const plusTard = () => (window.requestIdleCallback ? requestIdleCallback(demarrer, { timeout: 2000 }) : setTimeout(demarrer, 500));
  if (document.readyState === "complete") plusTard(); else addEventListener("load", plusTard, { once: true });
})();
