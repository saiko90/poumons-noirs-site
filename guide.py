"""Pages du guide (FR) : ce que le Sergent apprend dans l'appli, publié pour Google.
Textes tirés de l'appli (contenus/guide.json, voir outils/extraire_guide.py). Appelé par build.py."""
import json, os

ICI = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(ICI, "contenus", "guide.json"), encoding="utf-8"))
REP = {r["id"]: r for r in G["reponses"]}
MAJ = "2026-12-01"          # date de publication / dernière révision du guide
MAJ_NA = "2026-12-07"       # page « arrêter de fumer le 1er janvier » (FR + EN) et accueil du guide
NA_FR = "/guide/arreter-de-fumer-1er-janvier"
NA_EN = "/en/quit-smoking-new-year"
VISAGES = {"pointe": (384, 373), "crie": (326, 382), "sourire-en-coin": (303, 375), "salut": (420, 394), "sourire": (288, 374), "degout": (289, 375)}

PAGES = [
    ("nouvel_an", NA_FR, "Arrêter de fumer le 1er janvier",
     "Résolution 2027 : le plan du Sergent, des semaines d'avant jusqu'au premier mois, piège du réveillon compris."),
    ("envie", "/guide/envie-de-fumer", "Envie de fumer : tiens 3 minutes",
     "Une envie dure quelques minutes. La méthode pour la laisser crever, et les pièges qui font craquer."),
    ("jeu", "/ecrase-clopes", "Écrase-Clopes, le jeu contre l'envie",
     "Le petit jeu du SOS envie : trois minutes pour écraser l'envie. Gratuit, sans pub, et il marche hors ligne."),
    ("sevrage", "/guide/sevrage-tabagique", "Le sevrage tabagique",
     "Irritabilité, fatigue, faim, sommeil : ce que le manque te fait, combien de temps ça dure, et quoi faire."),
    ("preparer", "/guide/preparer-son-arret", "Préparer ton Jour J en 7 étapes",
     "Les 7 Classes du Sergent : ton ennemi, tes raisons, tes armes, ton plan, tes alliés, ton terrain, la veille."),
    ("aides", "/guide/aides-pour-arreter-de-fumer", "Les armes pour arrêter de fumer",
     "Patch, gomme, pastille, spray, lignes stop-tabac : ce qui existe, comment s'en servir, où le trouver."),
    ("calculateur", "/calculateur", "Combien te coûte la clope ?",
     "Le calculateur du Sergent : ce que t'as cramé par jour, par mois, par an."),
]


def pages(b):
    """b : le module build (tete, barre, pied, script_textes, typo_fr, e, TXT, BASE…)."""
    d = b.TXT["fr"]
    e, typo = b.e, b.typo_fr

    def t(s):
        return e(typo(s).replace(" %", "\u202f%"))

    def fil(nom, chemin, parent=True):
        etapes = [("Accueil", "/")] + ([("Guide", "/guide")] if parent else []) + ([] if chemin == "/guide" else [(nom, chemin)])
        liens = ' <span aria-hidden="true">/</span> '.join(
            f'<span aria-current="page">{t(n)}</span>' if c == chemin else f'<a href="{c}">{t(n)}</a>' for n, c in etapes)
        jsonld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": b.BASE + c} for i, (n, c) in enumerate(etapes, 1)]}
        return f'<nav class="fil" aria-label="Fil d\'Ariane">{liens}</nav>', jsonld

    def article_ld(titre, desc, chemin, maj=MAJ, langue="fr"):
        return {"@context": "https://schema.org", "@type": "Article", "headline": titre, "description": desc,
                "inLanguage": langue, "datePublished": maj, "dateModified": maj, "mainEntityOfPage": b.BASE + chemin,
                "image": f"{b.BASE}/img/og-{langue}-v2.jpg",
                "author": {"@type": "Organization", "name": "Opération Poumons Noirs", "url": b.BASE + "/"},
                "publisher": {"@type": "Organization", "name": "Swiss Digital Studio", "url": "https://www.swissdigitalstudio.ch"}}

    def faq_ld(ids):
        return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": REP[i]["question"],
             "acceptedAnswer": {"@type": "Answer", "text": REP[i]["reponse"] + (" " + REP[i]["conseil"] if REP[i]["conseil"] else "")}}
            for i in ids]}

    def sources(liste):
        if not liste:
            return ""
        liens = ", ".join(f'<a href="{e(s["url"])}" rel="noopener" target="_blank">{e(s["titre"])}</a>' for s in liste)
        return f'<p class="sources">Sources : {liens}.</p>'

    def reponse(i, niveau="h3"):
        r = REP[i]
        conseil = f'<p class="ordre-sergent"><b>Ordre du Sergent</b> {t(r["conseil"])}</p>' if r["conseil"] else ""
        return f'<section class="qr" id="{i}"><{niveau}>{t(r["question"])}</{niveau}><p>{t(r["reponse"])}</p>{conseil}{sources(r["sources"])}</section>'

    def cta():
        if b.PLAY_EN_LIGNE:
            titre, texte, bouton, lien = ("Le Sergent est sur Google Play",
                                          "Sur Android. Le SOS, les Classes et l'Arsenal sont gratuits, pour toujours. Le programme complet s'essaie 7 jours.",
                                          "Télécharger sur Google Play", b.lien_play("fr", "guide"))
        else:
            titre, texte, bouton, lien = (f"Le Sergent sort le {b.date_courte('fr').rsplit(' ', 1)[0]}",
                                          f"Sur Android, le {b.date_longue('fr')}. Signe ton ordre : tu reçois un e-mail le jour de la sortie.",
                                          d["signer"], "/#signer")
        return f"""<section class="guide-cta sombre" aria-labelledby="cta-titre"><div class="cadre guide-cta-grille">
{'<img src="/img/sergent/cadeau.webp" alt="" width="600" height="807" loading="lazy">' if b.habillage.CLASSE == 'noel' else '<img src="/img/sergent/salut.webp" alt="" width="420" height="394" loading="lazy">'}
<div><h2 id="cta-titre">{t(titre)}</h2><p>{t(texte)}</p><a class="bouton" href="{e(lien)}">{t(bouton)}</a></div>
</div></section>"""

    def suite(chemin):
        liens = "".join(f'<li><a href="{c}">{t(n)}</a></li>' for _, c, n, _ in PAGES if c != chemin)
        return f'<nav class="guide-suite sombre" aria-label="Le guide du Sergent"><div class="cadre"><h2>Le guide du Sergent</h2><ul>{liens}<li><a href="/guide">Tout le guide</a></li></ul></div></nav>'

    avert = ('<p class="guide-avert">Infos générales, pas un avis médical. Pour choisir, doser ou combiner une aide : ton pharmacien ou ton médecin. '
             'Urgence : 144 (Suisse), 15 (France), 112 (Europe).</p>')

    def page(chemin, titre_seo, desc, h1, chapeau, corps, jsonld, nom_fil, visage, extra_tete="", apres_corps="", avec_sources=True,
             entete=None, parent=True, classe="page-guide", apres_pied="", og=None, maj=MAJ, alt="", dp=None):
        """dp : textes de la page si le lien de langue doit mener ailleurs que /en (page traduite)."""
        dp = dp or d
        f, fil_ld = fil(nom_fil, chemin, parent)
        lds = [fil_ld] + jsonld
        extra = extra_tete + "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in lds)
        return f"""{b.tete(dp, 'fr', titre_seo, desc, chemin, extra=extra, alt=alt, og=og)}
<body class="{classe}">
<a class="visually-hidden" href="#titre">Aller au contenu</a>
{b.habillage.html()}
{b.barre(dp, 'fr', avec_sections=False, liens=[('/guide', 'Le guide'), ('/calculateur', 'Calculateur')])}
<main>
{entete(f) if entete else f"""<header class="guide-tete"><div class="cadre">
<img class="guide-visage" src="/img/sergent/{visage}.webp" alt="" width="{VISAGES[visage][0]}" height="{VISAGES[visage][1]}" loading="lazy">
{f}
<h1 id="titre">{t(h1)}</h1>
<p class="guide-chapeau">{t(chapeau)}</p>
<p class="guide-maj">Mis à jour le {b.date_courte('fr', b.date.fromisoformat(maj))}.{' Infos vérifiées sur les sources citées.' if avec_sources else ''}</p>
</div></header>"""}
{apres_corps}
<article class="papier guide"><div class="cadre guide-corps">
{corps}
</div></article>
{cta()}
{suite(chemin)}
</main>
{b.pied(dp)}
{b.script_textes(dp)}
{apres_pied}</body>
</html>
"""

    sortie = {}

    # ---------------------------------------------------------------- accueil du guide
    cartes = "".join(f'<a class="guide-carte" href="{c}"><h2>{t(n)}</h2><p>{t(x)}</p></a>' for _, c, n, x in PAGES)
    sortie["guide.html"] = page(
        "/guide", "Arrêter de fumer : le guide du Sergent Noclope",
        "Envies, sevrage, aides, préparation du Jour J : ce que le Sergent apprend à ses recrues pour arrêter de fumer. Direct, gratuit, avec les sources.",
        "Le guide du Sergent",
        "Arrêter de fumer, ça se prépare comme une opération. Voilà ce que le Sergent apprend à ses recrues : tenir face à une envie, encaisser le manque, choisir ses armes et préparer son Jour J. Sans blabla, avec les sources.",
        f'<div class="guide-cartes">{cartes}</div>{avert}',
        [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Le guide du Sergent", "inLanguage": "fr", "url": b.BASE + "/guide"}],
        "Guide", "pointe", avec_sources=False, maj=MAJ_NA)

    # ---------------------------------------------------------------- envie de fumer
    plan = next(c for c in G["classes"] if c["num"] == 4)
    ids_envie = ["duree_envie", "juste_une", "alcool", "soiree", "ennui", "stress", "une_taffe"]
    corps = f"""<h2>Une envie dure quelques minutes</h2>
<p>{t(REP['duree_envie']['reponse'])}</p>
<p class="ordre-sergent"><b>Ordre du Sergent</b> {t(REP['duree_envie']['conseil'])}</p>
{sources(REP['duree_envie']['sources'])}
<h2>Les 3 minutes du Sergent</h2>
<p>{t("Quand l'envie monte, tu ne négocies pas avec elle. Tu exécutes, dans l'ordre :")}</p>
<ol class="etapes">
<li><strong>{t("Respire.")}</strong> {t("Quatre secondes tu inspires, six secondes tu expires. L'envie hurle, mais elle a pas de mains. Toi, si. Et tes mains restent vides.")}</li>
<li><strong>{t("Bois.")}</strong> {t("Un grand verre d'eau. Maintenant. Pendant que tu bois, l'envie perd du terrain.")}</li>
<li><strong>{t("Bouge.")}</strong> {t("Vingt pompes. Détruis tes bras, pas tes poumons. Allez, mains au sol, et tu pousses.")}</li>
<li><strong>{t("Regarde-la passer.")}</strong> {t("T'as une envie, c'est tout. Une envie, ça se regarde passer comme un train. Tu montes pas dedans.")}</li>
</ol>
<p>{t("Quelques minutes plus tard, elle est partie. Retiens bien ça : elle part toujours.")}</p>
<p>{t("Dans l'appli, le bouton SOS lance ces trois minutes avec la voix du Sergent, ou une partie d'")}<a href="/ecrase-clopes">Écrase-Clopes</a>{t(" pour te vider la tête. Le jeu se joue aussi ici, gratuitement, et même hors ligne.")}</p>
<h2>Ta parade, prête à l'avance</h2>
<p>{t(plan['texte'])}</p>
<p class="ordre-sergent"><b>Ta mission</b> {t(plan['mission'])}</p>
<h2>Les pièges qui font craquer</h2>
{''.join(reponse(i) for i in ["juste_une", "alcool", "soiree", "ennui", "stress"])}
<h2>Et si tu craques ?</h2>
{reponse("une_taffe")}
{avert}"""
    titre = "Envie de fumer : comment tenir les 3 minutes"
    desc = ("Une envie de fumer dure en général 3 à 5 minutes. Comment la laisser passer : respirer, boire, bouger, "
            "une parade prête à l'avance, et les pièges de l'alcool et des soirées.")
    sortie["guide/envie-de-fumer.html"] = page("/guide/envie-de-fumer", titre, desc, "Envie de fumer : tiens 3 minutes",
        "Une envie, ça monte, ça frappe, et ça retombe. Ton boulot, c'est de tenir jusqu'à ce qu'elle retombe. Voilà comment.",
        corps, [article_ld(titre, desc, "/guide/envie-de-fumer"), faq_ld(ids_envie)], "Envie de fumer", "crie")

    # ---------------------------------------------------------------- sevrage
    ids_manque = ["irritable", "quand_ca_passe", "reves"]
    ids_corps = ["poids", "sommeil", "toux", "constipation", "vertiges", "cafe", "fatigue", "faim"]
    ids_tete = ["deprime", "concentration"]
    det = G["renfort"]["detresse"]
    detresse = (f'<div class="urgence" role="note"><p><strong>{t("Idées noires ? Tu appelles maintenant.")}</strong></p><ul>'
                f'<li>{t("Suisse : La Main Tendue,")} <a href="tel:143">143</a> {t("(24 h/24)")}</li>'
                f'<li>{t("France :")} <a href="tel:3114">3114</a> {t("(24 h/24, gratuit)")}</li>'
                f'<li>{t("Belgique : Centre de Prévention du Suicide,")} <a href="tel:{e(det["BE"]["tel_uri"])}">{e(det["BE"]["tel"])}</a></li>'
                f'<li>{t("Danger immédiat : 144 (Suisse), 15 (France), 112 (Europe).")}</li></ul></div>')
    corps = f"""<h2>Combien de temps dure le manque ?</h2>
<ul class="chrono">
<li><strong>{t("Dans les 24 heures")}</strong> {t("les premiers symptômes arrivent.")}</li>
<li><strong>{t("Vers le 3e jour")}</strong> {t("c'est le pic.")}</li>
<li><strong>{t("Après 2 à 4 semaines")}</strong> {t("le gros du manque est passé, parfois un peu plus.")}</li>
<li><strong>{t("Ensuite")}</strong> {t("restent des envies isolées, plus rares et plus faibles. Celles-là se gèrent.")}</li>
</ul>
{reponse("quand_ca_passe")}
<h2>Le manque</h2>
{reponse("irritable")}{reponse("reves")}
<h2>Le corps</h2>
{''.join(reponse(i) for i in ids_corps)}
<h2>La tête</h2>
{reponse("deprime")}{detresse}{reponse("concentration")}
{avert}"""
    titre = "Sevrage tabagique : symptômes, durée et comment tenir"
    desc = ("Le manque de nicotine arrive dans les 24 heures, culmine vers le 3e jour et baisse sur 2 à 4 semaines. "
            "Irritabilité, sommeil, faim, toux, moral : quoi faire, sources à l'appui.")
    sortie["guide/sevrage-tabagique.html"] = page("/guide/sevrage-tabagique", titre, desc, "Sevrage tabagique : ce qui t'attend",
        "Le manque, c'est pas ta personnalité. C'est ton cerveau qui réclame sa dose. Ça frappe fort au début, puis ça faiblit. Voilà à quoi t'attendre, et comment riposter.",
        corps, [article_ld(titre, desc, "/guide/sevrage-tabagique"), faq_ld(ids_manque + ids_corps + ids_tete)], "Sevrage tabagique", "sourire-en-coin")

    # ---------------------------------------------------------------- préparer son arrêt
    def phrase(s):
        return s[:1] + s[1:].lower()
    blocs = []
    for c in G["classes"]:
        cases = "".join(f"<li>{t(x)}</li>" for x in c["checklist"])
        blocs.append(f"""<section class="classe" id="classe-{c['num']}">
<h2><span class="classe-num">{c['num']}.</span> {t(phrase(c['titre']))}</h2>
<p class="classe-sous">{t(c['sous_titre'])}</p>
<p>{t(c['texte'])}</p>
<p class="ordre-sergent"><b>Ta mission</b> {t(c['mission'])}</p>
<ul class="cases">{cases}</ul>
</section>""")
    corps = "\n".join(blocs) + f'<p>{t("Tu as déjà arrêté ? Dans l’appli, choisis « J’ai déjà arrêté » à l’enrôlement : tes jours comptent, et le Sergent reprend à partir de là.")}</p>' + avert
    titre = "Arrêter de fumer : préparer son Jour J en 7 étapes"
    desc = ("Connaître ses déclencheurs, fixer ses raisons, choisir ses aides, préparer ses parades, prévenir ses proches, "
            "nettoyer le terrain : les 7 Classes du Sergent avant le Jour J.")
    sortie["guide/preparer-son-arret.html"] = page("/guide/preparer-son-arret", titre, desc, "Préparer ton Jour J en 7 étapes",
        G["classes_intro"], corps, [article_ld(titre, desc, "/guide/preparer-son-arret")], "Préparer son arrêt", "salut")

    # ---------------------------------------------------------------- les aides
    a = G["arsenal"]
    armes = "".join(f"""<section class="arme"><h3>{t(w['nom'])}</h3><p>{t(w['quoi'])}</p>
<p><strong>{t("Comment :")}</strong> {t(w['comment'])}</p><p><strong>{t("Pour qui :")}</strong> {t(w['pour_qui'])}</p></section>""" for w in a["armes"])
    noms_pays = {"CH": "Suisse", "FR": "France", "BE": "Belgique", "LU": "Luxembourg", "CA": "Canada"}
    lignes = "".join(
        f"""<div class="ligne-aide"><dt>{t(noms_pays[p])} : {t(l['nom'])}</dt>
<dd>{f'<a class="tel" href="tel:{e(l["tel_uri"])}">{e(l["tel"])}</a> ' if l.get('tel') else ''}{t(l['horaires'])} <a href="{e(l['web'])}" rel="noopener" target="_blank">{e(l['web'].split('//')[1].split('/')[0])}</a></dd></div>"""
        for p, l in G["renfort"]["lignes"].items())
    src = ", ".join(f'<a href="{e(s["url"])}" rel="noopener" target="_blank">{e(s["nom"])}</a>' for s in a["sources"])
    corps = f"""<h2>Les substituts nicotiniques</h2>
<p>{t("De la nicotine sans la fumée, le temps que tes réflexes crèvent. Presque tous les dégâts de la cigarette viennent de la fumée, pas de la nicotine.")}</p>
{armes}
<h2>Le combo</h2>
<p>{t(a['combo'])}</p>
<h2>Les médicaments sur ordonnance</h2>
<p>{t("Il existe aussi des médicaments sans nicotine, sur ordonnance. Ils ne conviennent pas à tout le monde et ils ont des effets secondaires : c'est ton médecin qui décide s'ils sont pour toi.")}</p>
<h2>Et la vape ?</h2>
<p>{t(a['vape_pour_fumeurs'])}</p>
<p>{t(a['pour_vapoteurs'])}</p>
<h2>Où les trouver</h2>
<dl class="ou"><dt>{t("En Suisse")}</dt><dd>{t(a['ou']['CH'])}</dd><dt>{t("En France")}</dt><dd>{t(a['ou']['FR'])}</dd><dt>{t("Ailleurs")}</dt><dd>{t(a['ou']['autre'])}</dd></dl>
<h2>À voir avec ton médecin d'abord</h2>
<p>{t(a['attention'])}</p>
<h2>Les lignes d'aide</h2>
<p>{t("Un conseiller au téléphone, ça aussi c'est une arme. Ces lignes sont tenues par des pros du sevrage.")}</p>
<dl class="lignes-aide">{lignes}</dl>
<h2>Les questions qui reviennent</h2>
{reponse("triche")}{reponse("enceinte")}
<p class="sources">Sources de l'Arsenal : {src}.</p>
<p class="guide-avert">{t(a['disclaimer'])}</p>"""
    titre = "Aides pour arrêter de fumer : patch, gomme, spray, lignes d'aide"
    desc = ("Patch, gomme, pastille, spray : à quoi ça sert, comment s'en servir, où les trouver en Suisse et en France. "
            "Plus les lignes stop-tabac en Suisse, France, Belgique et Luxembourg.")
    sortie["guide/aides-pour-arreter-de-fumer.html"] = page("/guide/aides-pour-arreter-de-fumer", titre, desc, "Les armes pour arrêter de fumer",
        a["intro"], corps, [article_ld(titre, desc, "/guide/aides-pour-arreter-de-fumer"), faq_ld(["triche", "enceinte"])], "Les aides", "sourire")

    # ---------------------------------------------------------------- calculateur
    jour, prix, paquet, ans = 15, float(d["prixDefaut"]), 20, 10
    par_an = jour / paquet * prix * 365
    def chf(x, dec=0):
        from decimal import Decimal, ROUND_HALF_UP
        q = Decimal(str(x)).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_UP)
        return f"{q:,.{dec}f}".replace(",", "'")
    exemple = (f"{jour} cigarettes par jour, à {d['prixDefaut']} CHF le paquet de {paquet} : {chf(jour / paquet * prix, 2)} CHF par jour, "
               f"{chf(par_an / 12)} CHF par mois, {chf(par_an)} CHF par an. En {ans} ans : {chf(par_an * ans)} CHF, "
               f"et {chf(jour * 365 * ans)} cigarettes, soit {f'{jour * 365 * ans * 0.084 / 1000:.1f}'.replace('.', ',')} km mises bout à bout.")
    corps = f"""<h2>Comment le Sergent calcule</h2>
<p>{t("Cigarettes par jour, divisées par le nombre de cigarettes du paquet, fois le prix du paquet : ça donne ce que tu brûles chaque jour. Fois 365 pour une année, fois le nombre d'années pour le total. Le calcul tourne dans ton navigateur : rien n'est envoyé.")}</p>
<h2>Un exemple</h2>
<p>{t(exemple)}</p>
<h2>Et cet argent, tu en fais quoi ?</h2>
<p>{t("Dans l'appli, tu choisis ce que tu t'offres avec l'argent gardé, un vrai truc avec un vrai prix. Le Sergent compte chaque franc avec toi, jusqu'à ce que tu puisses te l'offrir.")}</p>"""
    titre = "Combien coûte la cigarette ? Le calculateur du Sergent"
    desc = "Calcule ce que la clope t'a coûté : par jour, par mois, par an et depuis que tu fumes. Prix du paquet en CHF ou en euros. Gratuit, sans inscription."
    calc = b.section_pertes(d, avec_tete=False, lien=False)
    sortie["calculateur.html"] = page("/calculateur", titre, desc, "Combien coûte la cigarette ?",
        "Rentre combien tu fumes et le prix de ton paquet. Le Sergent fait le compte, et il te dit ce qu'il en pense.",
        corps, [{"@context": "https://schema.org", "@type": "WebApplication", "name": "Le calculateur du Sergent", "url": b.BASE + "/calculateur",
                 "applicationCategory": "HealthApplication", "operatingSystem": "Tous", "inLanguage": "fr",
                 "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CHF"}}],
        "Calculateur", "degout", apres_corps=calc, avec_sources=False)
    # ---------------------------------------------------------------- Écrase-Clopes
    grades = [("Recrue", 0), ("Soldat", 8000), ("Caporal", 15000), ("Sergent", 22000), ("Commando", 30000),
              ("Lieutenant", 40000), ("Capitaine", 52000), ("Légende", 70000)]
    lignes_grades = "".join(f"<tr><td>{t(g)}</td><td>{'dès le départ' if p == 0 else t(f'{p:,} points'.replace(',', chr(8239)))}</td></tr>" for g, p in grades)
    faq_jeu = [
        ("Écrase-Clopes est gratuit ?", "Oui, ici comme dans l'appli. Pas d'achat dans le jeu, rien à débloquer : tout est là dès la première partie."),
        ("Il y a des pubs ?", "Non. Zéro pub, ni sur le site ni dans l'appli."),
        ("Le jeu marche hors ligne ?", "Oui. Dans l'appli Android, il tourne sans réseau. Sur le site, ouvre la page une fois avec du réseau : ensuite, elle se rouvre et se joue même sans connexion."),
        ("Faut-il créer un compte ?", "Non. Tu ouvres la page et tu joues. Ton record reste sur ton appareil, nulle part ailleurs."),
        ("Ça aide vraiment à ne pas fumer ?", "Le jeu occupe tes mains et ta tête pendant les quelques minutes que dure une envie. Ce n'est pas un traitement : pour arrêter, combine-le avec un plan et, si tu veux, des aides."),
    ]
    questions = "".join(f"<section class=\"qr\"><h3>{t(q)}</h3><p>{t(r)}</p></section>" for q, r in faq_jeu)
    corps = f"""<h2>Comment on joue</h2>
<p>{t("Glisse une pièce vers sa voisine pour en aligner trois ou plus : elles sautent, les autres tombent, et les réactions en chaîne rapportent gros. Tu as trois minutes. Quand le chrono tombe, l'envie aussi.")}</p>
<ul class="pieces">
<li><strong>{t("4 en ligne : la roquette.")}</strong> {t("Elle nettoie toute sa ligne ou toute sa colonne.")}</li>
<li><strong>{t("En L ou en T : la grenade.")}</strong> {t("Elle fait sauter tout ce qui l'entoure.")}</li>
<li><strong>{t("5 en ligne : le crâne.")}</strong> {t("Échange-le avec une pièce : toutes celles de la même couleur explosent. Deux crânes ensemble, et c'est tout le plateau qui part.")}</li>
</ul>
<p>{t("Plus de coup possible ? Le plateau se mélange tout seul. Au clavier : les flèches pour te déplacer, Entrée pour choisir une pièce puis sa voisine.")}</p>
<h2>Les grades</h2>
<p>{t("Ton score te donne ton grade. Le Sergent ne fait pas de cadeau.")}</p>
<table class="grades"><thead><tr><th scope="col">Grade</th><th scope="col">Score</th></tr></thead><tbody>{lignes_grades}</tbody></table>
<h2>Pourquoi trois minutes ?</h2>
<p>{t("Parce qu'une envie de fumer dure en général 3 à 5 minutes. Elle monte, elle frappe, puis elle retombe. Le jeu occupe tes mains et ta tête le temps qu'elle crève.")} <a href="/guide/envie-de-fumer">{t("Tenir face à une envie de fumer, la méthode complète.")}</a></p>
<h2>Gratuit, sans pub, hors ligne</h2>
<p>{t("Pas de pub, pas de compte, pas de pièces à acheter. Ton record reste dans ton navigateur. Et une fois la page ouverte avec du réseau, elle se rouvre même sans connexion : en mode avion, dans le train, au fond d'une cave.")}</p>
<h2>Dans l'appli</h2>
<p>{t("Dans Opération Poumons Noirs, Écrase-Clopes est dans le SOS envie : quand l'envie monte, le Sergent te lance une partie, et il commente chaque coup. Mêmes règles, et il tourne hors ligne aussi.")}</p>
<h2>Questions</h2>
{questions}"""
    titre = "Écrase-Clopes : petit jeu gratuit, sans pub et hors ligne"
    desc = ("Le petit jeu du Sergent contre l'envie de fumer : aligne les clopes, écrase-les, tiens trois minutes. "
            "Gratuit, sans pub, sans inscription, et il marche hors ligne.")
    chapeau = ("Une envie de fumer dure quelques minutes. Une partie aussi. Aligne les clopes, fais-les sauter, "
               "tiens trois minutes : quand le chrono tombe, l'envie est morte.")

    def entete_jeu(f):
        atouts = "".join(f"<li>{t(x)}</li>" for x in ("Gratuit, pour toujours", "Zéro pub", "Sans compte", "Marche hors ligne"))
        return f"""<header class="guide-tete jeu-tete"><div class="cadre jeu-grille">
<div class="jeu-intro">
{f}
<h1 id="titre">Écrase-Clopes <span class="h1-sous">{t("le petit jeu contre l'envie de fumer")}</span></h1>
</div>
<div id="ecrase-clopes" class="jeu" data-lang="fr"><p class="jeu-aide">{t("Le jeu a besoin de JavaScript pour tourner.")}</p></div>
<div class="jeu-details">
<p class="guide-chapeau">{t(chapeau)}</p>
<ul class="jeu-atouts">{atouts}</ul>
<p class="guide-maj">Mis à jour le {b.date_courte('fr', b.date.fromisoformat(MAJ))}.</p>
</div>
</div></header>"""

    jeu_ld = {"@context": "https://schema.org", "@type": "VideoGame", "name": "Écrase-Clopes", "url": b.BASE + "/ecrase-clopes",
              "description": desc, "inLanguage": "fr", "genre": ["Puzzle", "Match 3"], "gamePlatform": ["Navigateur web", "Android"],
              "applicationCategory": "Game", "operatingSystem": "Web, Android", "isAccessibleForFree": True,
              "image": f"{b.BASE}/img/og-jeu-fr.jpg",
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CHF"},
              "publisher": {"@type": "Organization", "name": "Swiss Digital Studio", "url": "https://www.swissdigitalstudio.ch"}}
    faq_ld_jeu = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq_jeu]}
    sw = ('<script>if ("serviceWorker" in navigator) addEventListener("load", () => '
          'navigator.serviceWorker.register("/sw-jeu.js", { scope: "/ecrase-clopes" }).catch(() => {}));</script>\n')
    sortie["ecrase-clopes.html"] = page("/ecrase-clopes", titre, desc, "", chapeau, corps + avert, [jeu_ld, faq_ld_jeu],
        "Écrase-Clopes", "", entete=entete_jeu, parent=False, classe="page-guide page-jeu", avec_sources=False,
        extra_tete='<meta property="og:image:alt" content="Écrase-Clopes, le jeu du Sergent">', og="og-jeu-fr",
        apres_pied='<script src="/jeu.js?v=2" defer></script>\n' + sw)

    # ---------------------------------------------------------------- arrêter de fumer le 1er janvier (FR + EN)
    alt_na = (f'<link rel="alternate" hreflang="fr" href="{b.BASE}{NA_FR}"><link rel="alternate" hreflang="en" href="{b.BASE}{NA_EN}">'
              f'<link rel="alternate" hreflang="x-default" href="{b.BASE}{NA_FR}">')
    depart = ("Dai, Milkman et Riis 2014, l'effet « nouveau départ » (Management Science)", "https://doi.org/10.1287/mnsc.2014.1901")
    combo = next((s["nom"], s["url"]) for s in a["sources"] if "combinaison" in s["nom"])
    lignes_na = "".join(
        f"""<div class="ligne-aide"><dt>{t(noms_pays[p])} : {t(l['nom'])}</dt>
<dd>{f'<a class="tel" href="tel:{e(l["tel_uri"])}">{e(l["tel"])}</a> ' if l.get('tel') else ''}{t(l['horaires'])} <a href="{e(l['web'])}" rel="noopener" target="_blank">{e(l['web'].split('//')[1].split('/')[0])}</a></dd></div>"""
        for p, l in G["renfort"]["lignes"].items())

    def src(liste):
        return sources([{"titre": n, "url": u} for n, u in liste])

    corps = f"""<h2>Pourquoi le 1er janvier marche</h2>
<p>{t("Une nouvelle année, ça donne un vrai coup de motivation. Des chercheurs de l'université de Pennsylvanie l'ont mesuré : après un repère dans le calendrier (une nouvelle semaine, un nouveau mois, une nouvelle année, un anniversaire), les gens se lancent plus souvent dans leurs objectifs. Ils appellent ça l'effet « nouveau départ ».")}</p>
<p>{t("Mais la motivation, ça s'use vite. Le plan, non. Ce qui compte, c'est une date fixée à l'avance et une préparation sérieuse. Si ton réveillon s'annonce comme un champ de mines, prends le 2 janvier : même plan, un jour plus tard.")}</p>
<p class="ordre-sergent"><b>Ordre du Sergent</b> {t("Choisis ta date aujourd'hui et écris-la. Le 1er ou le 2 janvier, pas « début janvier ».")}</p>
{src([depart])}
<h2>D'ici au 31 décembre : prépare l'opération</h2>
<p>{t("D'ici au réveillon, t'as le temps de préparer le terrain. Six missions, dans l'ordre :")}</p>
<ol class="etapes">
<li><strong>{t("Repère tes déclencheurs.")}</strong> {t("Pendant trois jours, note chaque clope : l'heure, l'endroit, avec qui, ce que tu faisais. Ce sont tes ennemis, et tu vas les recroiser en janvier.")}</li>
<li><strong>{t("Écris tes raisons.")}</strong> {t("Trois, avec tes mots, sur un papier que tu gardes sur toi. Le jour où l'envie gueulera, c'est elles que tu reliras.")}</li>
<li><strong>{t("Choisis tes armes, et achète-les avant.")}</strong> {t("Le patch pour la base, plus une gomme, une pastille ou un spray quand l'envie attaque : ensemble, ils font mieux qu'une seule forme. Le 1er janvier est férié : passe à la pharmacie avant, et fais valider par ton pharmacien.")}</li>
<li><strong>{t("Prépare tes parades.")}</strong> {t("Pour chaque déclencheur, une riposte prête : le café du matin pris ailleurs, une marche après le repas, un grand verre d'eau, le SOS de l'appli.")}</li>
<li><strong>{t("Recrute tes alliés.")}</strong> {t("Les fêtes, c'est la famille et les amis au complet : annonce ta date. Demande à ceux qui fument de ne jamais t'en proposer.")}</li>
<li><strong>{t("Nettoie le terrain.")}</strong> {t("La veille, plus un paquet, plus un briquet, plus un cendrier. Ni chez toi, ni dans la voiture, ni au fond d'une poche.")}</li>
</ol>
{src([combo])}
<p>{t("Le détail de chaque étape :")} <a href="/guide/preparer-son-arret">{t("préparer son Jour J en 7 étapes")}</a>{t(", et")} <a href="/guide/aides-pour-arreter-de-fumer">{t("les aides pour arrêter de fumer")}</a>.</p>
<h2>Le réveillon : le piège</h2>
<p>{t("La nuit du 31, c'est le pire terrain possible : de l'alcool, des gens qui fument ou vapotent sur le balcon, et minuit qui te souffle « allez, une dernière ».")}</p>
<p class="ordre-sergent"><b>Ordre du Sergent</b> {t("Pas de dernière clope à minuit. Ta dernière, tu la fumes avant de partir. Et au réveillon, tu y vas sans paquet ni briquet : sans munitions, pas de tir.")}</p>
{reponse("soiree")}{reponse("alcool")}
<h2>Le 1er janvier : Jour J</h2>
<p>{t("Le matin, la première clope est souvent la plus automatique. Change le décor : le café ailleurs que d'habitude, une douche direct, et tu sors marcher. Si tu as choisi le patch, colle-le en te levant, comme l'indique la notice.")}</p>
<p>{t("Quand l'envie monte, rappelle-toi qu'elle dure quelques minutes, en général 3 à 5. Respire, bois un verre d'eau, bouge, et regarde-la passer. Dans l'appli, le bouton SOS lance ces trois minutes avec la voix du Sergent, ou une partie d'")}<a href="/ecrase-clopes">Écrase-Clopes</a>.</p>
{sources(REP['duree_envie']['sources'])}
<p><a href="/guide/envie-de-fumer">{t("Tenir face à une envie de fumer, la méthode complète.")}</a></p>
<h2>Les 3 premiers jours</h2>
<p>{t("Le manque arrive dans les 24 heures et tape le plus fort vers le troisième jour : nerfs à vif, sommeil en vrac, faim, tête dans le brouillard. C'est ton cerveau qui réclame sa dose, pas ta personnalité. Ensuite, ça baisse sur 2 à 4 semaines.")}</p>
<p class="ordre-sergent"><b>Ordre du Sergent</b> {t("Préviens tes proches que t'es en guerre cette semaine. Et quand ça monte, sors marcher 5 minutes.")}</p>
{sources(REP['irritable']['sources'])}
<p><a href="/guide/sevrage-tabagique">{t("Le sevrage tabagique : symptômes, durée et comment tenir.")}</a></p>
<h2>Le premier mois</h2>
<p>{t("Les 28 premiers jours sont les plus durs : c'est là que se joue ta résolution. Ensuite, les envies reviennent de moins en moins souvent, et de moins en moins fort.")}</p>
{reponse("juste_une")}{reponse("une_taffe")}
<h2>Tes renforts</h2>
<p>{t("Un conseiller stop-tabac au téléphone, c'est gratuit, et c'est une arme de plus. Ces lignes sont tenues par des pros du sevrage :")}</p>
<dl class="lignes-aide">{lignes_na}</dl>
<h2>Le Sergent dans ta poche</h2>
<p>{t("Opération Poumons Noirs, c'est l'appli où un sergent instructeur te sort de la clope : les 7 Classes pour préparer ton Jour J, un ordre vocal par jour pendant un an, des appels vidéo aux heures critiques, et le SOS de trois minutes quand l'envie monte.")}</p>
{avert}"""
    titre = "Arrêter de fumer le 1er janvier 2027 : le plan du Sergent"
    desc = ("Résolution 2027 : arrêter de fumer. Le plan avant le 1er janvier, le piège du réveillon, "
            "les 3 premiers jours et le premier mois. Avec les sources.")
    sortie[NA_FR.lstrip("/") + ".html"] = page(NA_FR, titre, desc, "Arrêter de fumer le 1er janvier 2027",
        "Arrêter de fumer au Nouvel An, c'est la résolution classique. Elle se gagne avec un plan, pas avec la volonté d'un soir de fête. "
        "Voilà le plan du Sergent : les semaines d'avant, la nuit du 31, le Jour J, les trois premiers jours et le premier mois.",
        corps, [article_ld(titre, desc, NA_FR, MAJ_NA), faq_ld(["soiree", "alcool", "juste_une", "une_taffe"])],
        "Arrêter le 1er janvier", "salut", maj=MAJ_NA, alt=alt_na, dp=dict(d, autreChemin=NA_EN))

    # ---- version anglaise : même plan, sources en anglais
    den = dict(b.TXT["en"], autreChemin=NA_FR)

    def src_en(liste):
        liens = ", ".join(f'<a href="{e(u)}" rel="noopener" target="_blank">{e(n)}</a>' for n, u in liste)
        return f'<p class="sources">Sources: {liens}.</p>'

    def qr_en(q, r, ordre, liste):
        return (f'<section class="qr"><h3>{e(q)}</h3><p>{e(r)}</p>'
                f'<p class="ordre-sergent"><b>Sergeant\'s order</b> {e(ordre)}</p>{src_en(liste)}</section>')

    NHS_ENVIES = ("NHS: triggers and cravings", "https://www.nhs.uk/better-health/quit-smoking/staying-smoke-free/understand-your-smoking-triggers-and-cravings/")
    NHS_MANQUE = ("NHS: nicotine withdrawal", "https://www.nhs.uk/better-health/quit-smoking/staying-smoke-free/managing-nicotine-withdrawal-symptoms")
    NCI_MANQUE = ("NCI (cancer.gov): nicotine withdrawal", "https://www.cancer.gov/about-cancer/causes-prevention/risk/tobacco/withdrawal-fact-sheet")
    qa_en = [
        ("A party is coming up. How do I hold out?",
         "A party is three traps: alcohol, other people smoking or vaping, and habit. Have your line ready: “No thanks, I've quit.” "
         "Stay near the people who don't touch it, keep an alcohol-free drink in your hand, and avoid the balcony. Nothing says you have to stay until the end.",
         "Before you go: your line, your alcohol-free drink, your leaving time.", [NHS_ENVIES, NCI_MANQUE]),
        ("Can I have a drink?",
         "You can. But alcohol weakens your control and makes cravings harder to push back. For many people, it's the nastiest trap of the first weeks. "
         "The NHS even advises alcohol-free drinks for the first 28 days.",
         "This month: no alcohol, or very little, away from people who smoke or vape, with an exit plan.", [NHS_ENVIES, NCI_MANQUE]),
        ("Does just one really count?",
         "YES. The pros' rule is “not a single puff”, and it gets better results. In one study, the vast majority of people who smoked, even a little, "
         "in their second week were still smoking six months later. “Just one” is addiction's favourite lie.",
         "Someone offers you one: “No. I've quit.” And you move.",
         [("NCSCT: the not-a-puff rule", "https://www.ncsct.co.uk/publications/not_a_puff_rule"), ("Kenford et al. 1994 (JAMA)", "https://pubmed.ncbi.nlm.nih.gov/8301790/")]),
        ("I gave in and took a puff. Is it all over?",
         "No. One or two is a slip. A relapse is going back to how it was. Your streak may go back to zero. You don't: you keep what you've learned and the days you've won. "
         "Many people need several attempts before they win. The real danger is “I've blown it anyway”. That trap, you refuse.",
         "Throw out whatever's lying around, write down what made you fall, and get back in the fight now.",
         [("smokefree.gov: slips and relapses", "https://smokefree.gov/challenges-when-quitting/stick-with-it/slips-relapses")]),
    ]
    helplines = [
        ("England", "NHS Smokefree National Helpline", "0300 123 1044", "+443001231044", "Free.",
         "https://www.nhs.uk/live-well/quit-smoking/nhs-stop-smoking-services-help-you-quit/"),
        ("United States", "1-800-QUIT-NOW", "1-800-784-8669", "+18007848669",
         "Toll-free, run by the National Cancer Institute: it connects you to your state's quitline. Hours vary by state.",
         "https://smokefree.gov/tools-tips/speak-expert"),
        ("Canada", "Health Canada quitline", G["renfort"]["lignes"]["CA"]["tel"], G["renfort"]["lignes"]["CA"]["tel_uri"],
         "It connects you to your province's or territory's service. Hours vary by province.",
         G["renfort"]["lignes"]["CA"]["web"]),
    ]
    lignes_en = "".join(
        f"""<div class="ligne-aide"><dt>{e(pays)}: {e(nom)}</dt>
<dd><a class="tel" href="tel:{e(uri)}">{e(tel)}</a> {e(note)} <a href="{e(web)}" rel="noopener" target="_blank">{e(web.split('//')[1].split('/')[0])}</a></dd></div>"""
        for pays, nom, tel, uri, note, web in helplines)
    combo_en = ("Cochrane: doses, durations and forms of NRT (combination)", combo[1])
    corps_en = f"""<h2>Why January 1 works</h2>
<p>A new year gives you a real motivation boost. Researchers at the Wharton School measured it: after a landmark in the calendar (a new week, a new month, a new year, a birthday), people take on their goals more often. They call it the fresh start effect.</p>
<p>But motivation wears off fast. A plan doesn't. What counts is a date set in advance and serious preparation. If your New Year's Eve looks like a minefield, pick January 2: same plan, one day later.</p>
<p class="ordre-sergent"><b>Sergeant's order</b> Pick your date today and write it down. January 1 or January 2, not “early January”.</p>
{src_en([("Dai, Milkman & Riis 2014, The Fresh Start Effect (Management Science)", depart[1])])}
<h2>Between now and December 31: prepare the operation</h2>
<p>Between now and New Year's Eve, you have time to prepare the ground. Six missions, in order:</p>
<ol class="etapes">
<li><strong>Spot your triggers.</strong> For three days, write down every cigarette: the time, the place, who you were with, what you were doing. Those are your enemies, and you'll meet them again in January.</li>
<li><strong>Write down your reasons.</strong> Three of them, in your own words, on a piece of paper you keep on you. The day the craving screams, that's what you'll read.</li>
<li><strong>Choose your weapons, and buy them early.</strong> A patch for the base, plus gum, a lozenge or a spray when the craving attacks: together, they work better than one form alone. January 1 is a public holiday, so go to the pharmacy before, and check with your pharmacist.</li>
<li><strong>Prepare your counter-attacks.</strong> For each trigger, a response ready to go: morning coffee somewhere else, a walk after meals, a big glass of water, the SOS in the app.</li>
<li><strong>Recruit your allies.</strong> The holidays bring the whole family and all your friends together: announce your date. Ask the smokers never to offer you one.</li>
<li><strong>Clear the ground.</strong> The day before: not one pack, not one lighter, not one ashtray left. Not at home, not in the car, not at the bottom of a pocket.</li>
</ol>
{src_en([combo_en])}
<h2>New Year's Eve: the trap</h2>
<p>The night of the 31st is the worst ground there is: alcohol, people smoking or vaping on the balcony, and midnight whispering “come on, one last one”.</p>
<p class="ordre-sergent"><b>Sergeant's order</b> No last cigarette at midnight. You smoke your last one before you leave. And you go to the party with no pack and no lighter: no ammo, no shot.</p>
{qr_en(*qa_en[0])}{qr_en(*qa_en[1])}
<h2>January 1: Quit Day</h2>
<p>In the morning, the first cigarette is often the most automatic one. Change the scenery: coffee somewhere other than usual, straight into the shower, and out for a walk. If you chose the patch, put it on when you get up, as the leaflet says.</p>
<p>When a craving rises, remember it lasts a few minutes, usually 3 to 5. Breathe, drink a glass of water, move, and watch it pass. In the app, the SOS button runs those three minutes with the Sergeant's voice, or a round of <a href="/en#jeu">Cig Crush</a>.</p>
{src_en([NHS_ENVIES, NCI_MANQUE])}
<h2>The first 3 days</h2>
<p>Withdrawal kicks in within 24 hours and hits hardest around day three: short temper, broken sleep, hunger, a foggy head. That's your brain demanding its dose, not your personality. After that, it eases off over 2 to 4 weeks.</p>
<p class="ordre-sergent"><b>Sergeant's order</b> Warn the people around you that you're at war this week. And when it builds up, go for a 5-minute walk.</p>
{src_en([NHS_MANQUE, NCI_MANQUE])}
<h2>The first month</h2>
<p>The first 28 days are the hardest: that's where your resolution is won or lost. After that, cravings come back less and less often, and less and less hard.</p>
{qr_en(*qa_en[2])}{qr_en(*qa_en[3])}
<h2>Your reinforcements</h2>
<p>A quit-smoking adviser on the phone is free, and it's one more weapon. These lines are run by people who do this for a living:</p>
<dl class="lignes-aide">{lignes_en}</dl>
<h2>The Sergeant in your pocket</h2>
<p>Operation Black Lungs is the app where a drill sergeant gets you off cigarettes: boot camp to prepare your Quit Day, one voiced order a day for a year, video calls at the critical hours, and a three-minute SOS when a craving rises.</p>
<p class="guide-avert">General information, not medical advice. To choose, dose or combine a quit aid: your pharmacist or doctor. Emergency: 112 (Europe), 999 (UK), 911 (US and Canada).</p>"""
    titre_en = "Quit Smoking on January 1, 2027: The Drill Sergeant's Plan"
    desc_en = ("New Year's resolution 2027: quit smoking. The plan before January 1, the New Year's Eve trap, "
               "the first 3 days and the first month. With sources.")
    h1_en = "Quit smoking on January 1, 2027"
    chapeau_en = ("Quitting on New Year's Day is the classic resolution. You win it with a plan, not with party-night willpower. "
                  "Here's the Sergeant's plan: the weeks before, the night of the 31st, Quit Day, the first three days and the first month.")
    etapes = [("Home", "/en"), ("Quit on January 1", NA_EN)]
    fil_en = ' <span aria-hidden="true">/</span> '.join(
        f'<span aria-current="page">{e(n)}</span>' if c == NA_EN else f'<a href="{c}">{e(n)}</a>' for n, c in etapes)
    lds_en = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": b.BASE + c} for i, (n, c) in enumerate(etapes, 1)]},
        article_ld(titre_en, desc_en, NA_EN, MAJ_NA, "en"),
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r + " " + o}} for q, r, o, _ in qa_en]},
    ]
    extra_en = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in lds_en)
    img_cta = ('<img src="/img/sergent/cadeau.webp" alt="" width="600" height="807" loading="lazy">' if b.habillage.CLASSE == 'noel'
               else '<img src="/img/sergent/salut.webp" alt="" width="420" height="394" loading="lazy">')
    sortie[NA_EN.lstrip("/") + ".html"] = f"""{b.tete(den, 'en', titre_en, desc_en, NA_EN, extra=extra_en, alt=alt_na)}
<body class="page-guide">
<a class="visually-hidden" href="#titre">Skip to content</a>
{b.habillage.html()}
{b.barre(den, 'en', avec_sections=False)}
<main>
<header class="guide-tete"><div class="cadre">
<img class="guide-visage" src="/img/sergent/salut.webp" alt="" width="{VISAGES['salut'][0]}" height="{VISAGES['salut'][1]}" loading="lazy">
<nav class="fil" aria-label="Breadcrumb">{fil_en}</nav>
<h1 id="titre">{e(h1_en)}</h1>
<p class="guide-chapeau">{e(chapeau_en)}</p>
<p class="guide-maj">Updated {b.date_courte('en', b.date.fromisoformat(MAJ_NA))}. Facts checked against the sources cited.</p>
</div></header>
<article class="papier guide"><div class="cadre guide-corps">
{corps_en}
</div></article>
<section class="guide-cta sombre" aria-labelledby="cta-titre"><div class="cadre guide-cta-grille">
{img_cta}
<div><h2 id="cta-titre">The Sergeant is on Google Play</h2><p>On Android. The SOS, boot camp and the Arsenal are free, forever. The full program comes with a 7-day free trial.</p><a class="bouton" href="{e(b.lien_play('en', 'guide'))}">{e(den['playBouton'])}</a></div>
</div></section>
</main>
{b.pied(den)}
{b.script_textes(den)}
</body>
</html>
"""
    return sortie


def urls():
    """Adresses du guide pour le plan du site (la page du 1er janvier a son entrée à part, avec sa version anglaise)."""
    return ["/guide"] + [c for _, c, _, _ in PAGES if c != NA_FR]


def sitemap(base):
    """Entrées du guide dans sitemap.xml."""
    lignes = [f"<url><loc>{base}{u}</loc><lastmod>{MAJ_NA if u == '/guide' else MAJ}</lastmod></url>" for u in urls()]
    alt = (f'<xhtml:link rel="alternate" hreflang="fr" href="{base}{NA_FR}"/>'
           f'<xhtml:link rel="alternate" hreflang="en" href="{base}{NA_EN}"/>')
    lignes += [f"<url><loc>{base}{u}</loc><lastmod>{MAJ_NA}</lastmod>{alt}</url>" for u in (NA_FR, NA_EN)]
    return "\n".join(lignes) + "\n"
