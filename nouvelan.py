"""Habillage du Nouvel An : fusées et confettis dorés (site/nouvelan.js), neige sur les feuilles,
compte à rebours du 1er janvier et offre −20 %.
Tout se retire seul, dans le navigateur, à la fin de l'offre (FIN). Ensuite, ACTIF = False puis python3 build.py pour nettoyer le code."""
from noel import _neige

ACTIF = True
FIN = "2027-01-15T23:00:00Z"      # fin de l'offre nouvel-an-2027 dans la Play Console (16 janvier 0 h, heure suisse)
JOUR_J = "2027-01-01T00:00:00"    # sans fuseau : minuit à l'heure du visiteur
CLASSE = "nouvel-an"


def html():
    return ""


def tete():
    """Dans le <head> : la date est vérifiée avant l'affichage, une offre finie n'apparaît jamais."""
    if not ACTIF:
        return ""
    return (f'<script>if(Date.now()>=Date.parse("{FIN}"))document.documentElement.className="nv-fini"</script>\n'
            f'<style>{css()}</style>\n<script src="/nouvelan.js?v=1" data-fin="{FIN}" defer></script>')


def css():
    return " ".join(f"""
.nv-hors {{ display: none; }}
.nv-fini .nv {{ display: none !important; }}
.nv-fini .nv-hors {{ display: block; }}
.nouvel-an .feuille::before {{ content: ""; position: absolute; z-index: 2; left: -6px; right: -6px; top: -14px; height: 22px; pointer-events: none;
  background: {_neige()} repeat-x 0 0 / 160px 22px; filter: drop-shadow(0 2px 2px rgba(0, 0, 0, .22)); }}
.neige {{ position: fixed; inset: 0; width: 100%; height: 100%; z-index: 7; pointer-events: none; }}
.fusees {{ position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; pointer-events: none; mix-blend-mode: screen; }}
.jeu {{ position: relative; z-index: 8; }}
.nv-liens {{ display: flex; flex-wrap: wrap; align-items: center; gap: .9rem 1.4rem; margin: 1.3rem 0 0; }}
.nv-liens a:not(.bouton) {{ color: var(--os); font-weight: 700; text-shadow: 0 2px 14px rgba(0, 0, 0, .9); }}
.nv-visuel {{ grid-area: video; align-self: center; justify-self: center; width: min(100%, 400px); height: auto; }}
""".split())
