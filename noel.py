"""Habillage de Noël du site : guirlande lumineuse, boules, neige (site/noel.js), bonnet du Sergent.
En janvier : ACTIF = False, puis python3 build.py. Tout disparaît, rien d'autre à toucher."""
from urllib.parse import quote

ACTIF = False     # Noël 2026 terminé : voir nouvelan.py

CLASSE = "noel"

FESTON = 180          # largeur d'un feston de la guirlande, en px
HAUT = 48             # hauteur de la bande guirlande


def _url(svg):
    return 'url("data:image/svg+xml,' + quote(" ".join(svg.split()), safe=" =:/'(),.;-") + '")'


def _y(t):
    """Le fil : courbe M0 4 Q90 44 180 4, x = 180 t."""
    return 4 + 80 * t * (1 - t)


AMPOULES = {          # couche : (couleur du verre, cœur clair, positions t sur le feston)
    "a": ("#ff3b3b", "#ffd1c9", (0.1, 0.7)),
    "b": ("#ffc23d", "#fff3c4", (0.3, 0.9)),
    "c": ("#6fd35a", "#e3ffd2", (0.5,)),
}


def _couche(cle):
    verre, coeur, positions = AMPOULES[cle]
    corps = ""
    for t in positions:
        x, y = FESTON * t, _y(t) + 9.5
        corps += (f"<circle cx='{x:.1f}' cy='{y:.1f}' r='12' fill='url(%23h{cle})'/>"
                  f"<ellipse cx='{x:.1f}' cy='{y:.1f}' rx='3.5' ry='5.6' fill='url(%23v{cle})'/>")
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{FESTON}' height='{HAUT}' viewBox='0 0 {FESTON} {HAUT}'><defs>"
           f"<radialGradient id='h{cle}'><stop offset='0' stop-color='{verre}' stop-opacity='.55'/><stop offset='1' stop-color='{verre}' stop-opacity='0'/></radialGradient>"
           f"<radialGradient id='v{cle}' cx='.45' cy='.4' r='.7'><stop offset='0' stop-color='{coeur}'/><stop offset='.55' stop-color='{verre}'/><stop offset='1' stop-color='{verre}' stop-opacity='.85'/></radialGradient>"
           f"</defs>{corps}</svg>")
    return _url(svg.replace("%23", "#"))


def _fil():
    douilles = "".join(f"<rect x='{FESTON * t - 2.4:.1f}' y='{_y(t) - 0.5:.1f}' width='4.8' height='5.5' rx='1' fill='#1f2a1a' stroke='#56664a' stroke-width='.6'/>"
                       for t in (0.1, 0.3, 0.5, 0.7, 0.9))
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{FESTON}' height='{HAUT}' viewBox='0 0 {FESTON} {HAUT}'>"
           f"<path d='M0 4 Q90 44 180 4' fill='none' stroke='#56664a' stroke-width='1.6'/>{douilles}</svg>")
    return _url(svg)


BOULES = {            # dégradé du verre : reflet, couleur, ombre
    "rouge": ("#ff9a9a", "#d81e2a", "#4d0006"),
    "or": ("#fff0b8", "#d9a92c", "#5a3b04"),
    "kaki": ("#dfe8b0", "#7f8a45", "#262b10"),
    "argent": ("#ffffff", "#c9ccd2", "#4b5058"),
}


def _boule(nom):
    clair, couleur, ombre = BOULES[nom]
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' width='30' height='36' viewBox='0 0 30 36'><defs>"
           f"<radialGradient id='g' cx='.36' cy='.36' r='.78'><stop offset='0' stop-color='{clair}'/><stop offset='.38' stop-color='{couleur}'/><stop offset='1' stop-color='{ombre}'/></radialGradient>"
           "<linearGradient id='c' x1='0' x2='1'><stop offset='0' stop-color='#8a6a1c'/><stop offset='.45' stop-color='#f2d27a'/><stop offset='1' stop-color='#7a5a14'/></linearGradient></defs>"
           "<path d='M12.6 2.2 q2.4 -3.2 4.8 0' fill='none' stroke='#c9a23a' stroke-width='1.1'/>"
           "<rect x='10.5' y='1.8' width='9' height='5.6' rx='1.2' fill='url(#c)'/>"
           "<circle cx='15' cy='21' r='14' fill='url(#g)'/>"
           "<path d='M3.4 18.5 q11.6 6 23.2 0' fill='none' stroke='#ffffff' stroke-opacity='.18' stroke-width='1.4'/>"
           "<ellipse cx='9.6' cy='14.8' rx='3.6' ry='2.1' fill='#fff' fill-opacity='.6' transform='rotate(-38 9.6 14.8)'/></svg>")
    return _url(svg)


def _neige():
    """Congère posée sur le haut des feuilles (raccord parfait à 160 px)."""
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' width='160' height='22' viewBox='0 0 160 22'>"
           "<path d='M0 22 V11 C 8 7, 18 4, 30 7 S 50 13, 63 9 S 86 2, 101 6 S 124 13, 138 9 S 154 8, 160 11 V22 Z' fill='#fbfcff'/>"
           "<path d='M0 22 V16 C 20 14, 40 17, 60 15 S 100 13, 120 16 S 150 15, 160 16 V22 Z' fill='#dfe6f2'/></svg>")
    return _url(svg)


def html():
    """La guirlande et ses boules, juste après <body>."""
    if not ACTIF:
        return ""
    boules = "".join(f'<span class="boule boule-{i}"></span>' for i in range(1, 5))
    return f'<div class="guirlande" aria-hidden="true"><span class="ampoules a"></span><span class="ampoules b"></span><span class="ampoules c"></span>{boules}</div>'


def tete():
    """Styles et script de Noël, dans le <head>."""
    if not ACTIF:
        return ""
    return f"<style>{css()}</style>\n<script src=\"/noel.js?v=1\" defer></script>"


def css():
    return " ".join(f"""
.guirlande {{ position: absolute; top: 0; left: 0; right: 0; height: {HAUT}px; z-index: 6; pointer-events: none; overflow-x: clip; background: {_fil()} repeat-x 0 0 / {FESTON}px {HAUT}px; }}
.ampoules {{ position: absolute; inset: 0; background-repeat: repeat-x; background-size: {FESTON}px {HAUT}px; animation: scintille 2.6s ease-in-out infinite; will-change: opacity; }}
.ampoules.a {{ background-image: {_couche("a")}; }}
.ampoules.b {{ background-image: {_couche("b")}; animation-duration: 3.4s; animation-delay: -1.3s; }}
.ampoules.c {{ background-image: {_couche("c")}; animation-duration: 2.1s; animation-delay: -.7s; }}
@keyframes scintille {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .38; }} }}
.boule {{ position: absolute; top: 9px; width: 30px; height: calc(var(--fil) + 36px); margin-left: -15px; transform-origin: 50% 0; animation: balance 4.8s ease-in-out infinite alternate; }}
.boule::before {{ content: ""; position: absolute; left: 14.5px; top: 0; width: 1px; height: calc(var(--fil) + 2px); background: rgba(230, 225, 211, .5); }}
.boule::after {{ content: ""; position: absolute; left: 0; bottom: 0; width: 30px; height: 36px; background: var(--verre) no-repeat 0 0 / 30px 36px; filter: drop-shadow(0 8px 10px rgba(0, 0, 0, .55)); }}
.boule {{ scale: .72; }}
.boule-1 {{ left: 10px; --fil: 64px; --verre: {_boule("rouge")}; animation-duration: 4.4s; }}
.boule-2 {{ display: none; --verre: {_boule("or")}; animation-duration: 5.6s; animation-delay: -2s; }}
.boule-3 {{ display: none; --verre: {_boule("argent")}; animation-duration: 5s; animation-delay: -3.1s; }}
.boule-4 {{ left: calc(100% - 10px); --fil: 104px; --verre: {_boule("kaki")}; animation-duration: 4.9s; animation-delay: -1.1s; }}
@media (min-width: 1300px) {{ .boule {{ scale: 1; }} .boule-1 {{ left: 26px; --fil: 58px; }} .boule-4 {{ left: calc(100% - 26px); --fil: 76px; }} }}
@media (min-width: 1400px) {{ .boule-2 {{ display: block; left: 66px; --fil: 106px; }} .boule-3 {{ display: block; left: calc(100% - 68px); --fil: 128px; }} }}
@keyframes balance {{ from {{ transform: rotate(-6deg); }} to {{ transform: rotate(6deg); }} }}
.barre .cadre {{ padding-top: 2.6rem; }}
.feuille::before {{ content: ""; position: absolute; z-index: 2; left: -6px; right: -6px; top: -14px; height: 22px; pointer-events: none;
  background: {_neige()} repeat-x 0 0 / 160px 22px; filter: drop-shadow(0 2px 2px rgba(0, 0, 0, .22)); }}
.neige {{ position: fixed; inset: 0; width: 100%; height: 100%; z-index: 7; pointer-events: none; }}
.jeu {{ position: relative; z-index: 8; }}
@media (max-width: 1199px) {{ .ouverture {{ padding-top: 5.8rem; }} }}
@media (max-width: 560px) {{ .barre .cadre {{ padding-top: 2.3rem; }} .boule-4 {{ --fil: 112px; }} }}
@media (prefers-reduced-motion: reduce) {{ .ampoules, .boule {{ animation: none; }} }}
""".split())
