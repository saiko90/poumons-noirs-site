"""Pages du guide (FR) : ce que le Sergent apprend dans l'appli, publié pour Google.
Textes tirés de l'appli (contenus/guide.json, voir outils/extraire_guide.py). Appelé par build.py."""
import json, os

ICI = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(ICI, "contenus", "guide.json"), encoding="utf-8"))
REP = {r["id"]: r for r in G["reponses"]}
MAJ = "2026-12-01"          # date de publication / dernière révision du guide
VISAGES = {"pointe": (384, 373), "crie": (326, 382), "sourire-en-coin": (303, 375), "salut": (420, 394), "sourire": (288, 374), "degout": (289, 375)}

PAGES = [
    ("envie", "/guide/envie-de-fumer", "Envie de fumer : tiens 3 minutes",
     "Une envie dure quelques minutes. La méthode pour la laisser crever, et les pièges qui font craquer."),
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

    def fil(nom, chemin):
        etapes = [("Accueil", "/"), ("Guide", "/guide")] + ([] if chemin == "/guide" else [(nom, chemin)])
        liens = ' <span aria-hidden="true">/</span> '.join(
            f'<span aria-current="page">{t(n)}</span>' if c == chemin else f'<a href="{c}">{t(n)}</a>' for n, c in etapes)
        jsonld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": b.BASE + c} for i, (n, c) in enumerate(etapes, 1)]}
        return f'<nav class="fil" aria-label="Fil d\'Ariane">{liens}</nav>', jsonld

    def article_ld(titre, desc, chemin):
        return {"@context": "https://schema.org", "@type": "Article", "headline": titre, "description": desc,
                "inLanguage": "fr", "datePublished": MAJ, "dateModified": MAJ, "mainEntityOfPage": b.BASE + chemin,
                "image": f"{b.BASE}/img/og-fr-v2.jpg",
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
                                          "Télécharger sur Google Play", b.PLAY_URL)
        else:
            titre, texte, bouton, lien = (f"Le Sergent sort le {b.date_courte('fr').rsplit(' ', 1)[0]}",
                                          f"Sur Android, le {b.date_longue('fr')}. Signe ton ordre : tu reçois un e-mail le jour de la sortie.",
                                          d["signer"], "/#signer")
        return f"""<section class="guide-cta sombre" aria-labelledby="cta-titre"><div class="cadre guide-cta-grille">
{'<img src="/img/sergent/cadeau.webp" alt="" width="600" height="807" loading="lazy">' if b.habillage.ACTIF else '<img src="/img/sergent/salut.webp" alt="" width="420" height="394" loading="lazy">'}
<div><h2 id="cta-titre">{t(titre)}</h2><p>{t(texte)}</p><a class="bouton" href="{e(lien)}">{t(bouton)}</a></div>
</div></section>"""

    def suite(chemin):
        liens = "".join(f'<li><a href="{c}">{t(n)}</a></li>' for _, c, n, _ in PAGES if c != chemin)
        return f'<nav class="guide-suite sombre" aria-label="Le guide du Sergent"><div class="cadre"><h2>Le guide du Sergent</h2><ul>{liens}<li><a href="/guide">Tout le guide</a></li></ul></div></nav>'

    avert = ('<p class="guide-avert">Infos générales, pas un avis médical. Pour choisir, doser ou combiner une aide : ton pharmacien ou ton médecin. '
             'Urgence : 144 (Suisse), 15 (France), 112 (Europe).</p>')

    def page(chemin, titre_seo, desc, h1, chapeau, corps, jsonld, nom_fil, visage, extra_tete="", apres_corps="", avec_sources=True):
        f, fil_ld = fil(nom_fil, chemin)
        lds = [fil_ld] + jsonld
        extra = extra_tete + "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in lds)
        return f"""{b.tete(d, 'fr', titre_seo, desc, chemin, extra=extra, alt="")}
<body class="page-guide">
<a class="visually-hidden" href="#titre">Aller au contenu</a>
{b.habillage.html()}
{b.barre(d, 'fr', avec_sections=False, liens=[('/guide', 'Le guide'), ('/calculateur', 'Calculateur')])}
<main>
<header class="guide-tete"><div class="cadre">
<img class="guide-visage" src="/img/sergent/{visage}.webp" alt="" width="{VISAGES[visage][0]}" height="{VISAGES[visage][1]}" loading="lazy">
{f}
<h1 id="titre">{t(h1)}</h1>
<p class="guide-chapeau">{t(chapeau)}</p>
<p class="guide-maj">Mis à jour le {b.date_courte('fr', b.date.fromisoformat(MAJ))}.{' Infos vérifiées sur les sources citées.' if avec_sources else ''}</p>
</div></header>
{apres_corps}
<article class="papier guide"><div class="cadre guide-corps">
{corps}
</div></article>
{cta()}
{suite(chemin)}
</main>
{b.pied(d)}
{b.script_textes(d)}
</body>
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
        "Guide", "pointe", avec_sources=False)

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
<p>{t("Dans l'appli, le bouton SOS lance ces trois minutes avec la voix du Sergent, ou une partie d'Écrase-Clopes pour te vider la tête.")}</p>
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
    return sortie


def urls():
    """Adresses du guide pour le plan du site."""
    return ["/guide"] + [c for _, c, _, _ in PAGES]
