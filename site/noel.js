/* Neige de Noël : un canvas fixe, sans clic (pointer-events: none). Rien si l'utilisateur limite les animations. */
(() => {
  const calme = matchMedia("(prefers-reduced-motion: reduce)");
  if (calme.matches || !document.body) return;
  const lecture = document.body.classList.contains("page-guide");
  let c, ctx, L = 0, H = 0, flocons = [], dernier = 0, tourne = false;

  function flocon(partout) {
    const r = Math.random() ** 2 * 2.4 + 0.7;
    return {
      x: Math.random() * L, y: partout ? Math.random() * H : -8 - Math.random() * 40, r,
      v: 16 + r * 13 + Math.random() * 12, a: Math.random() * 6.283, f: 0.5 + Math.random(),
      o: (lecture ? 0.25 : 0.35) + Math.random() * 0.45,
    };
  }

  function taille() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    L = window.innerWidth; H = window.innerHeight;
    c.width = Math.round(L * dpr); c.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    let n = L < 700 ? 38 : L < 1200 ? 60 : 85;
    if (lecture) n = Math.round(n * 0.45);
    while (flocons.length < n) flocons.push(flocon(true));
    flocons.length = n;
  }

  function image(t) {
    if (!tourne) return;
    const dt = dernier ? Math.min(0.05, (t - dernier) / 1000) : 0.016;
    dernier = t;
    ctx.clearRect(0, 0, L, H);
    ctx.fillStyle = "#fff";
    for (const f of flocons) {
      f.a += f.f * dt;
      f.y += f.v * dt;
      f.x += Math.sin(f.a) * 14 * dt + 6 * dt;
      if (f.y > H + 6) Object.assign(f, flocon(false));
      if (f.x > L + 6) f.x = -6;
      ctx.globalAlpha = f.o;
      ctx.beginPath();
      ctx.arc(f.x, f.y, f.r, 0, 6.283);
      ctx.fill();
    }
    requestAnimationFrame(image);
  }

  function lancer() {
    if (tourne || document.hidden) return;
    tourne = true; dernier = 0;
    requestAnimationFrame(image);
  }

  function demarrer() {
    c = document.createElement("canvas");
    c.className = "neige";
    c.setAttribute("aria-hidden", "true");
    document.body.appendChild(c);
    ctx = c.getContext("2d");
    taille();
    lancer();
    window.addEventListener("resize", taille);
    document.addEventListener("visibilitychange", () => { if (document.hidden) tourne = false; else lancer(); });
    calme.addEventListener?.("change", () => { if (calme.matches) { tourne = false; c.remove(); } });
  }

  const plusTard = () => (window.requestIdleCallback ? requestIdleCallback(demarrer, { timeout: 2500 }) : setTimeout(demarrer, 600));
  if (document.readyState === "complete") plusTard(); else window.addEventListener("load", plusTard, { once: true });
})();
