#!/usr/bin/env python3
"""Extrait de l'appli (assets/contenus) les textes publiés dans le guide du site → contenus/guide.json.
Seulement le français, version clope. Les médicaments sur ordonnance ne sont jamais nommés sur le site :
les phrases qui les citent sont réécrites, les sources qui les nomment sont retirées.
Usage : python3 outils/extraire_guide.py /chemin/vers/app/src/main/assets/contenus"""
import json, os, re, sys

APP = sys.argv[1]
ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, "..", "contenus", "guide.json")
INTERDITS = re.compile(r"var[ée]nicline|bupropion|cytisin|champix|zyban|clozapine|olanzapine|th[ée]ophylline", re.I)

REECRITURES = {
    "Varénicline et bupropion : déconseillés pendant la grossesse.":
        "Les médicaments sans nicotine sur ordonnance sont déconseillés pendant la grossesse.",
    "varénicline (preuves faibles, hors autorisation, avec un médecin)":
        "un médicament sur ordonnance (preuves faibles, avec un médecin)",
    "tu prends clozapine, olanzapine, théophylline… La fumée (pas la nicotine) accélère leur élimination : à l'arrêt, leur dose peut devoir changer.":
        "tu prends un traitement au long cours : la fumée (pas la nicotine) accélère l'élimination de certains médicaments, et à l'arrêt leur dose peut devoir changer.",
    # Le site n'a pas les écrans de l'appli : on retire les renvois au Renfort, au QG, au journal, au profil.
    "un verre d'eau, 20 pompes, ou le bouton SOS.": "un verre d'eau, 20 pompes, ou le SOS de l'appli.",
    "note dans le journal ce qui t'a fait tomber": "note ce qui t'a fait tomber",
    "Ouvre le Renfort et appelle une ligne d'écoute.": "Appelle une ligne d'écoute : les numéros sont juste en dessous.",
    "Et la ligne stop-tabac existe : tu la trouves dans le Renfort du QG.": "Et la ligne stop-tabac existe : un conseiller au téléphone, gratuitement.",
    "Choisis tes armes dans l'Arsenal, puis va voir": "Choisis tes armes, puis va voir",
    "Repère le Renfort dans le QG": "Note le numéro de la ligne stop-tabac",
    "Puis active ton binôme dans ton profil.": "Puis choisis ton binôme.",
    "Active ton binôme dans ton profil": "Choisis ton binôme",
    "Et tu dors. Demain matin, je t'appelle.": "Et tu dors.",
}

def fr(x):
    return x.get("fr") if isinstance(x, dict) else x

def propre(t):
    for a, b in REECRITURES.items():
        t = t.replace(a, b)
    if INTERDITS.search(t):
        raise SystemExit(f"Nom de médicament à réécrire : {t[:120]}")
    return t

classes = json.load(open(os.path.join(APP, "classes.json"), encoding="utf-8"))
sante = json.load(open(os.path.join(APP, "sante.json"), encoding="utf-8"))

g = {"verifie_le": sante["_meta"]["verifie_le"], "classes": [], "reponses": [], "arsenal": {}, "renfort": {}}
g["classes_intro"] = propre(fr(classes["accueil"]["texte"]))
for i, c in enumerate(classes["classes"], 1):
    g["classes"].append({
        "num": i, "titre": propre(fr(c["titre"])), "sous_titre": propre(fr(c["sous_titre"])), "texte": propre(fr(c["texte"])),
        "mission": propre(fr(c["mission"])), "checklist": [propre(fr(x)) for x in c["checklist"]],
    })
for r in sante["reponses"]:
    sources = [{"titre": t, "url": u} for t, u in zip(r.get("sources") or [], r.get("urls") or [])
               if not INTERDITS.search(t) and not INTERDITS.search(u)]
    g["reponses"].append({"id": r["id"], "theme": r["theme"], "question": propre(fr(r["question"])),
                          "reponse": propre(fr(r["reponse"])), "conseil": propre(fr(r.get("conseil") or "")), "sources": sources})
a = sante["arsenal"]
g["arsenal"] = {
    "intro": propre(fr(a["intro"])),
    "armes": [{"nom": fr(w["nom"]), "quoi": propre(fr(w["quoi"])), "comment": propre(fr(w["comment"])), "pour_qui": propre(fr(w["pour_qui"]))}
              for w in a["armes"]],
    "combo": propre(fr(a["combo"])),
    "vape_pour_fumeurs": propre(fr(a["vape_pour_fumeurs"])),
    "pour_vapoteurs": propre(fr(a["pour_vapoteurs"])),
    "ou": {k: propre(fr(v)) for k, v in a["ou"].items()},
    "attention": propre(fr(a["attention"])),
    "disclaimer": propre(fr(a.get("disclaimer") or "")),
    "sources": [s for s in (a.get("sources") or []) if not INTERDITS.search(json.dumps(s, ensure_ascii=False))],
}
r = sante["renfort"]
g["renfort"] = {
    "lignes": {p: {"nom": fr(l["nom"]), "tel": l.get("tel"), "tel_uri": l.get("tel_uri"), "horaires": propre(fr(l.get("horaires") or "")),
                   "web": l.get("web")} for p, l in r["lignes"].items() if p in ("CH", "FR", "BE", "LU", "CA")},
    "detresse": {p: {"nom": fr(l["nom"]), "tel": l.get("tel"), "tel_uri": l.get("tel_uri")} for p, l in r["detresse"].items() if p in ("CH", "FR", "BE", "CA")},
    "urgences": {p: r["urgences"].get(p) for p in ("CH", "FR", "CA", "autre")},
}
texte = json.dumps(g, ensure_ascii=False, indent=1)
assert not INTERDITS.search(texte), "un nom de médicament est resté"
os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
open(SORTIE, "w", encoding="utf-8").write(texte)
print("contenus/guide.json :", len(g["classes"]), "classes,", len(g["reponses"]), "réponses,", len(g["arsenal"]["armes"]), "armes")
