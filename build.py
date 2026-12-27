#!/usr/bin/env python3
"""Construit le site Opération Poumons Noirs (FR + EN) dans site/."""
import html, json, os, re, sys
from urllib.parse import quote
from datetime import date, datetime
from zoneinfo import ZoneInfo

import nouvelan as habillage   # décor de saison : nouvelan.py (Nouvel An) ou noel.py (Noël)

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, "site")
BASE = os.environ.get("PN_BASE", "https://www.poumonsnoirs.com")
MOTIFS = ["lundi", "cachette", "vape", "craque", "pause", "prix", "bravo"]

# Jour J : sortie estimée sur Google Play (le compte à rebours s'arrête à minuit, heure suisse).
# Pour déplacer la date, change cette ligne et relance build.py : compteur, date affichée et FAQ suivent.
LANCEMENT = date(2026, 12, 4)

# Google Play : passe PLAY_EN_LIGNE à True dès que la fiche est publique (les boutons du guide mènent alors au Play Store).
PLAY_URL = "https://play.google.com/store/apps/details?id=ch.swissdigitalstudio.poumonsnoirs"
PLAY_EN_LIGNE = True

e = html.escape

JOURS_SEMAINE = {"fr": ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"],
                 "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}
MOIS = {"fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
        "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]}


def date_courte(l, j=LANCEMENT):
    if l == "fr":
        return f"{j.day}{'er' if j.day == 1 else ''} {MOIS['fr'][j.month - 1]} {j.year}"
    return f"{MOIS['en'][j.month - 1]} {j.day}, {j.year}"


def date_longue(l, j=LANCEMENT):
    jour = JOURS_SEMAINE[l][j.weekday()]
    return f"{jour} {date_courte(l, j)}" if l == "fr" else f"{jour}, {date_courte(l, j)}"


def typo_fr(s):
    """Espaces insécables de la typographie française."""
    s = re.sub(r" ([?!:;»])", " \\1", s)
    s = s.replace("« ", "« ")
    return s


TXT = {
    "fr": {
        "chemin": "/", "autre": "en", "autreChemin": "/en", "autreLangue": "English", "locale": "fr_FR",
        "recuChemin": "/ordre",
        "title": "Opération Poumons Noirs : arrête de fumer avec un sergent instructeur",
        "desc": "Le Sergent Noclope, un sergent instructeur dans ta poche pour arrêter de fumer ou de vapoter : 365 ordres vocaux, des appels vidéo quand tu craques, un SOS contre les envies et zéro pitié. Bientôt sur Android.",
        "marque": "Poumons Noirs", "navLabel": "Navigation", "navProgramme": "Le programme", "navCalcul": "Combien t'as cramé", "navMission": "Envoie le Sergent", "navJeu": "Écrase-Clopes", "navMedias": "Médias", "navGuide": "Le guide",
        "h1": "Arrête de fumer. C'est un ordre.",
        "chapeau": "Opération Poumons Noirs, c'est l'appli où un sergent instructeur te sort de la clope. Un ordre vocal par jour pendant un an, un SOS quand l'envie monte, et pas une once de pitié.",
        "jjTitre": "Sortie sur Google Play dans", "jjUnites": ["jours", "heures", "minutes", "secondes"],
        "jjAvant": "Jour J : ", "jjApres": ". L'appli est déjà en test sur Android.",
        "jjFiniGros": "Jour J", "jjFini": "Lancement imminent sur Google Play.",
        "ordreTitre": "Ordre de mobilisation", "ordreRef": "Réf. PN-365",
        "destLabel": "Destinataire", "dest": "Toi.", "objetLabel": "Objet", "objet": "Ta dernière cigarette.", "dureeLabel": "Durée", "duree": "365 jours. Pas un de moins.",
        "ordreTexte": "Chaque matin, le Sergent te donne ton ordre du jour. Chaque envie, tu l'écrases. Tu ne discutes pas.",
        "ecouterOrdre": "Écouter l'ordre", "ecouterAide": "Monte le son. Il ne parle pas, il aboie.",
        "ordreLigne": "Destinataire : toi. Objet : ta dernière cigarette. Durée : 365 jours, pas un de moins.",
        "barreCta": "Signer l'ordre", "barreCtaCourt": "Signer", "langueCourt": "EN",
        "altSergent": "Le Sergent Noclope te pointe du doigt en hurlant.", "altEcrase": "Le Sergent écrase une cigarette dans son poing.",
        "signatureLabel": "Signature de la recrue (ton e-mail)", "emailPlaceholder": "ton@email.ch", "signer": "Signer l'ordre",
        "signatureMini": "Tu reçois un seul e-mail, le jour de la sortie. Ton adresse est effacée au bout de 6 mois.",
        "progTitre": "Le programme", "progChapeau": "Douze mois de discipline, dans ta poche.",
        "prog": [
            ("Il t'appelle. En vidéo.", "À tes heures de faiblesse, ton téléphone sonne : c'est le Sergent. Une envie ? C'est toi qui l'appelles, il décroche à toute heure."),
            ("365 ordres vocaux", "Chaque jour, un nouvel ordre, avec la vraie voix du Sergent. Il te parle de ta journée, pas d'une brochure."),
            ("SOS envie", "L'envie monte ? Un bouton. Trois minutes avec le Sergent ou sur Écrase-Clopes, et l'envie est morte."),
            ("Les Classes avant le Jour J", "Sept leçons pour connaître ton ennemi, choisir tes armes et monter ton plan de bataille. Déjà arrêté ? Tu reprends où tu en es."),
            ("L'Arsenal et ses réponses", "Substituts, médicaments, lignes d'aide : ce qui existe, sans blabla. Et des réponses franches aux questions du sevrage, avec leurs sources."),
            ("Ton argent, ton objectif", "Tu choisis ce que tu t'offres avec l'argent sauvé. Il compte chaque franc avec toi."),
            ("Le binôme", "Fais équipe avec un pote. Il flanche ? Envoie-lui le Sergent passer un savon."),
            ("Clope ou vape", "Tu vapotes ? Même combat, même sergent."),
        ],
        "progLiens": {
            2: [("/guide/envie-de-fumer", "Tenir face à une envie de fumer")],
            3: [("/guide/preparer-son-arret", "Les 7 Classes, en détail")],
            4: [("/guide/aides-pour-arreter-de-fumer", "Les aides pour arrêter de fumer"), ("/guide/sevrage-tabagique", "Le sevrage, symptôme par symptôme")],
            5: [("/calculateur", "Le calculateur du Sergent")],
        },
        "calcLien": "Comment le Sergent calcule, avec un exemple chiffré",
        "jeuLien": "Le jeu a sa page : gratuit, sans pub, et il marche même hors ligne",
        "faqGuide": "Envies, sevrage, aides pour arrêter : le guide du Sergent.",
        "progAvert": "Langage cru, réservé aux adultes. Si tu veux des câlins, passe ton chemin.",
        "capturesLabel": "Captures d'écran de l'appli",
        "captures": ["L'appel vidéo du Sergent", "Un sergent dans ta poche : l'ordre du jour", "SOS envie : trois minutes pour tuer l'envie", "Les Classes avant le Jour J", "Le QG : arsenal, réponses, renfort", "Le rapport de guerre", "Grades et trophées", "Mode clope ou vape"],
        "altAppel": "Le Sergent Noclope en appel vidéo te pointe du doigt : « Toi, oui toi : pose cette clope. »",
        "calcTitre": "Combien t'as cramé ?", "calcChapeau": "Rentre tes chiffres. Le Sergent fait le compte, et il te dit ce qu'il en pense.",
        "calcFeuille": "Rapport des pertes", "calcRef": "Formulaire PN-02",
        "parJour": "Clopes par jour", "prixPaquet": "Prix du paquet", "devise": "Devise", "parPaquet": "Clopes par paquet", "annees": "Années de clope",
        "devises": [("CHF", "CHF"), ("€", "€")], "prixDefaut": "9.50",
        "calculer": "Calculer les dégâts", "calcVide": "Remplis le rapport. Le Sergent attend.",
        "tuAsCrame": "Tu as cramé", "parAn": "Par an :", "parMois": "Par mois :", "clopesFumees": "Clopes fumées :", "boutABout": "Mises bout à bout :",
        "reecouter": "Rejouer", "reactionTexte": "Le Sergent a vu tes chiffres.",
        "missionTitre": "Envoie le Sergent à un pote",
        "missionChapeau": "Un pote qui arrête « lundi » depuis trois ans ? Choisis le motif, envoie-lui le lien. Il clique, et le Sergent s'occupe de lui.",
        "missionExemple": "« Paraît que t'arrêtes lundi ? Quel lundi, soldat ? On commence aujourd'hui. »",
        "missionFeuille": "Ordre de mission", "missionRef": "Réf. PN-07",
        "prenomLabel": "Prénom de ton pote (facultatif)", "prenomPlaceholder": "Kevin",
        "motifLegend": "Motif de l'intervention",
        "motifs": {
            "lundi": "Arrête « lundi » depuis des années", "cachette": "Fume en cachette", "vape": "Vapote toute la journée",
            "craque": "Vient de craquer", "pause": "Vit en pause clope", "prix": "Se plaint du prix des clopes", "bravo": "A arrêté : à féliciter",
        },
        "ecouterMessage": "Écouter le message", "preparerLien": "Préparer le lien", "lienPret": "Le lien de ton pote",
        "envoyerWa": "Envoyer sur WhatsApp", "copierLien": "Copier le lien", "partager": "Partager",
        "jeuTitre": "Écrase-Clopes", "jeuSansJs": "Le jeu a besoin de JavaScript pour tourner.", "jeuChapeau": "Le mini-jeu du SOS envie. Aligne trois clopes pour les écraser, enchaîne les combos, tiens trois minutes. Joue ici, puis bats ton score dans l'appli.",
        "mediasTitre": "Médias", "mediasChapeau": "Vidéos, captures et dossier presse. Journalistes : contact@swissdigitalstudio.ch",
        "video1": "Lève-toi", "video2": "Ton sergent de poche", "videosSergent": ["Toi, oui, toi", "Debout, soldat"],
        "presseTexte": "Le dossier presse contient l'icône, les bannières, les captures en français et en anglais, les visuels du Sergent (avec détourages), des textes de présentation et des extraits de sa voix.",
        "presseBouton": "Télécharger le dossier presse (ZIP, 10 Mo)",
        "faqTitre": "Questions des recrues",
        "faq": [
            ("C'est quoi, Opération Poumons Noirs ?", "Une appli Android pour arrêter de fumer ou de vapoter. Un sergent instructeur te donne un ordre vocal par jour pendant 365 jours, t'aide à tenir face aux envies et suit tes progrès : jours tenus, argent économisé, trophées."),
            ("Pourquoi un sergent qui t'insulte ?", "Parce que certains en ont marre des applis qui les félicitent pour rien. Le Sergent est dur, drôle et cru. Il est réservé aux adultes."),
            ("Combien ça coûte ?", "Le SOS, l'Écrase-Clopes, le rapport de guerre, les trophées, les Classes, l'Arsenal et le binôme sont gratuits, pour toujours. Le programme complet (les 365 ordres et les appels du Sergent) s'essaie 7 jours gratuitement, puis coûte 39.90 CHF (39,99 €) en paiement unique, sans abonnement. Ou 6.90 CHF (6,99 €) par mois, ou 14.90 CHF (14,99 €) par trimestre, résiliables à tout moment dans Google Play."),
            ("J'ai déjà arrêté. Ça sert encore ?", "Oui. À l'enrôlement, choisis « J'ai déjà arrêté » et la date de ton premier jour sans : ces jours comptent comme tenus, et le Sergent reprend à partir de là."),
            ("Le Sergent m'appelle vraiment ?", "Oui, dans l'appli : à tes heures de faiblesse, ton téléphone sonne et le Sergent apparaît en vidéo. Ce n'est pas un appel téléphonique, et tu peux couper les appels dans ton profil."),
            ("Ça marche pour la vape ?", "Oui. Le mode vape adapte le programme, les calculs et les ordres à la vapoteuse."),
            ("Et sur iPhone ?", "Pour l'instant, l'appli sort uniquement sur Android. Tu es sur iPhone ? Vote pour la version iOS sous le formulaire d'inscription : plus il y a de votes, plus elle arrive vite."),
            ("Mes données sont-elles en sécurité ?", "Tout reste sur ton téléphone. Seuls le binôme et le code recrue, si tu les utilises, passent par notre serveur, et tu peux tout effacer depuis l'appli. L'appli compte aussi quelques étapes de façon anonyme (sans identifiant), désactivables dans le Profil. Pas de pub, pas de pisteurs."),
            ("C'est un traitement médical ?", "Non. Opération Poumons Noirs n'est pas un dispositif médical et ne remplace pas un avis médical. Pour un accompagnement, parles-en à ton médecin ou à ton pharmacien."),
            ("Quand sort l'appli ?", f"La sortie sur Google Play est prévue le {date_courte('fr')}. D'ici là, elle est en test fermé. Signe ton ordre en haut de la page : tu reçois un e-mail le jour de la sortie."),
        ],
        "faqLien": "Les détails sont dans la politique de confidentialité.",
        "pied": "Opération Poumons Noirs est une appli de Swiss Digital Studio, Michaël Kaeser, Valais, Suisse.",
        "confidentialite": "Confidentialité", "suppression": "Supprimer mes données",
        # Page « un ordre t'attend »
        "recuTitle": "Le Sergent a un ordre de mission pour toi", "recuDesc": "Quelqu'un qui tient à toi t'envoie le Sergent. Ouvre et écoute.",
        "recuTitre": "Ordre de mission", "recuRef": "Réf. PN-07", "recuPour": "À l'attention de",
        "recuIntro": "Quelqu'un qui tient à toi a envoyé le Sergent. Écoute ton ordre jusqu'au bout.",
        "recuMotifLabel": "Motif", "recuAide": "Monte le son, soldat.",
        "recuSuiteTitre": "Et maintenant ?", "recuSuiteTexte": "Signe ton ordre de mobilisation : tu reçois un e-mail le jour où l'appli sort.",
        "recuRenvoyer": "Envoyer le Sergent à quelqu'un d'autre", "recuDecouvrir": "Découvrir l'appli",
        "js": {
            "erreurEmail": "Cette adresse ne passe pas. Vérifie ton e-mail.", "erreurReseau": "Pas de réseau. Réessaie dans un instant.",
            "recrueOk": "Recrue enregistrée. Le jour J, le Sergent vient te chercher.", "empreinteSigne": "Mobilisé", "empreinteRecu": "Ordre reçu",
            "voteIos": "Sur iPhone ? Vote pour la version iOS",
            "voteIosOk": "Vote iPhone compté. Laisse ton e-mail juste au-dessus : on te prévient quand la version iPhone sort.",
            "recrueOkIos": "Recrue enregistrée. On te prévient quand la version iPhone sort.",
            "voteIosFait": "Vote iPhone compté. Tu seras prévenu quand la version iPhone sort.",
            "copie": "Lien copié.", "copieManuelle": "Copie le lien ci-dessus à la main.",
            "waNom": "{n}, le Sergent a un ordre de mission pour toi :", "waSans": "Le Sergent a un ordre de mission pour toi :",
            "partageTitre": "Un ordre du Sergent", "soldat": "Soldat",
        },
    },
    "en": {
        "chemin": "/en", "autre": "fr", "autreChemin": "/", "autreLangue": "Français", "locale": "en_US",
        "recuChemin": "/order",
        "title": "Operation Black Lungs: quit smoking with a drill sergeant",
        "desc": "Sergeant Noclope, a drill sergeant in your pocket to quit smoking or vaping: 365 voiced orders, video calls when you crack, a craving SOS and zero mercy. Coming soon on Android.",
        "marque": "Black Lungs", "navLabel": "Navigation", "navProgramme": "The program", "navCalcul": "Money burned", "navMission": "Send the Sergeant", "navJeu": "Cig Crush", "navMedias": "Media",
        "h1": "Quit smoking. That's an order.",
        "chapeau": "Operation Black Lungs is the app where a drill sergeant gets you off cigarettes. One voiced order a day for a year, an SOS when cravings hit, and not an ounce of mercy.",
        "jjTitre": "On Google Play in", "jjUnites": ["days", "hours", "minutes", "seconds"],
        "jjAvant": "D-Day: ", "jjApres": ". The app is already in testing on Android.",
        "jjFiniGros": "D-Day", "jjFini": "Launching on Google Play any moment now.",
        "ordreTitre": "Mobilization order", "ordreRef": "Ref. BL-365",
        "destLabel": "To", "dest": "You.", "objetLabel": "Subject", "objet": "Your last cigarette.", "dureeLabel": "Duration", "duree": "365 days. Not one less.",
        "ordreTexte": "Every morning, the Sergeant gives you your order of the day. Every craving, you crush it. No discussion.",
        "ecouterOrdre": "Hear the order", "ecouterAide": "Turn the sound up. He doesn't talk, he barks.",
        "ordreLigne": "To: you. Subject: your last cigarette. Duration: 365 days, not one less.",
        "barreCta": "Sign up", "barreCtaCourt": "Sign up", "langueCourt": "FR",
        "altSergent": "Sergeant Noclope points at you, yelling.", "altEcrase": "The Sergeant crushes a cigarette in his fist.",
        "signatureLabel": "Recruit's signature (your email)", "emailPlaceholder": "you@email.com", "signer": "Sign the order",
        "signatureMini": "You get one single email, on launch day. Your address is deleted after 6 months.",
        "progTitre": "The program", "progChapeau": "Twelve months of discipline, in your pocket.",
        "prog": [
            ("He calls you. On video.", "At your weakest hours, your phone rings: it's the Sergeant. Craving? You call him, he picks up at any hour."),
            ("365 voiced orders", "A new order every day, in the Sergeant's real voice. He talks about your day, not a leaflet."),
            ("Craving SOS", "Craving coming? One button. Three minutes with the Sergeant or on Cig Crush, and the craving is dead."),
            ("Boot camp before D-Day", "Seven lessons to know your enemy, pick your weapons and build your battle plan. Already quit? Pick up where you are."),
            ("The Arsenal and its answers", "Nicotine replacement, medication, quitlines: what exists, no fluff. And straight answers to quitting questions, with sources."),
            ("Your money, your goal", "Pick what you'll buy with the money you save. He counts every cent with you."),
            ("Buddy mode", "Team up with a friend. Buddy slipping? Send the Sergeant to chew them out."),
            ("Smoke or vape", "You vape? Same fight, same sergeant."),
        ],
        "progAvert": "Crude language, adults only. If you want hugs, keep walking.",
        "capturesLabel": "App screenshots",
        "captures": ["The Sergeant's video call", "A sergeant in your pocket: the order of the day", "Craving SOS: three minutes to kill the craving", "Boot camp before D-Day", "HQ: arsenal, answers, backup", "The war report", "Ranks and trophies", "Smoke or vape mode"],
        "altAppel": "Sergeant Noclope on a video call points at you: “You, yes you: put that cigarette down.”",
        "calcTitre": "How much have you burned?", "calcChapeau": "Enter your numbers. The Sergeant does the math, and tells you what he thinks.",
        "calcFeuille": "Damage report", "calcRef": "Form BL-02",
        "parJour": "Cigarettes per day", "prixPaquet": "Pack price", "devise": "Currency", "parPaquet": "Cigarettes per pack", "annees": "Years smoking",
        "devises": [("$", "$"), ("€", "€"), ("£", "£"), ("CHF", "CHF")], "prixDefaut": "9.00",
        "calculer": "Count the damage", "calcVide": "Fill in the report. The Sergeant is waiting.",
        "tuAsCrame": "You've burned", "parAn": "Per year:", "parMois": "Per month:", "clopesFumees": "Cigarettes smoked:", "boutABout": "End to end:",
        "reecouter": "Replay", "reactionTexte": "The Sergeant has seen your numbers.",
        "missionTitre": "Send the Sergeant to a friend",
        "missionChapeau": "A friend who's been quitting “on Monday” for three years? Pick the reason, send them the link. They click, and the Sergeant takes care of them.",
        "missionExemple": "“I hear you're quitting on Monday? Which Monday, soldier? We start today.”",
        "missionFeuille": "Mission order", "missionRef": "Ref. BL-07",
        "prenomLabel": "Your friend's first name (optional)", "prenomPlaceholder": "Alex",
        "motifLegend": "Reason for intervention",
        "motifs": {
            "lundi": "Has been quitting “on Monday” for years", "cachette": "Smokes in secret", "vape": "Vapes all day long",
            "craque": "Just slipped", "pause": "Lives on smoke breaks", "prix": "Complains about cigarette prices", "bravo": "Quit: to be congratulated",
        },
        "ecouterMessage": "Hear the message", "preparerLien": "Get the link", "lienPret": "Your friend's link",
        "envoyerWa": "Send on WhatsApp", "copierLien": "Copy the link", "partager": "Share",
        "jeuTitre": "Cig Crush", "jeuSansJs": "The game needs JavaScript to run.", "jeuChapeau": "The craving SOS mini-game. Line up three cigarettes to crush them, chain combos, hold out for three minutes. Play here, then beat your score in the app.",
        "mediasTitre": "Media", "mediasChapeau": "Videos, screenshots and press kit. Journalists: contact@swissdigitalstudio.ch",
        "video1": "Get up (in French)", "video2": "Your pocket sergeant (in French)", "videosSergent": ["You, yes, you (in French)", "Up, soldier (in French)"],
        "presseTexte": "The press kit contains the icon, banners, screenshots in English and French, the Sergeant's artwork (with cut-outs), descriptions and clips of his voice.",
        "presseBouton": "Download the press kit (ZIP, 10 MB)",
        "faqTitre": "Recruits' questions",
        "faq": [
            ("What is Operation Black Lungs?", "An Android app to quit smoking or vaping. A drill sergeant gives you one voiced order a day for 365 days, helps you hold out against cravings and tracks your progress: days held, money saved, trophies."),
            ("Why a sergeant who insults you?", "Because some people are fed up with apps that congratulate them for nothing. The Sergeant is tough, funny and crude. Adults only."),
            ("How much does it cost?", "SOS, Cig Crush, the war report, trophies, boot camp, the Arsenal and buddy mode are free, forever. The full program (all 365 orders and the Sergeant's calls) comes with a 7-day free trial, then a one-time purchase of $39.99 (no subscription), or $6.99 a month or $14.99 a quarter, cancel anytime in Google Play. Prices are shown in your currency in the app."),
            ("I already quit. Is it still useful?", "Yes. When you enlist, pick “I already quit” and the date of your first smoke-free day: those days count as held, and the Sergeant takes it from there."),
            ("Does the Sergeant really call me?", "Yes, inside the app: at your weakest hours your phone rings and the Sergeant appears on video. It isn't a phone call, and you can turn calls off in your profile."),
            ("Does it work for vaping?", "Yes. Vape mode adapts the program, the numbers and the orders to vaping."),
            ("What about iPhone?", "For now, the app is launching on Android only. On iPhone? Vote for the iOS version under the sign-up form: the more votes, the sooner it comes."),
            ("Is my data safe?", "Everything stays on your phone. Only buddy mode and recruit codes, if you use them, go through our server, and you can delete it all from the app. The app also counts a few milestones anonymously (no identifier), which you can turn off in your Profile. No ads, no trackers."),
            ("Is it a medical treatment?", "No. Operation Black Lungs is not a medical device and is not a substitute for medical advice. For support, talk to your doctor or pharmacist."),
            ("When does the app launch?", f"Launch on Google Play is planned for {date_courte('en')}. Until then, it's in closed testing. Sign your order at the top of the page: you'll get an email on launch day."),
        ],
        "faqLien": "Details are in the privacy policy.",
        "pied": "Operation Black Lungs is an app by Swiss Digital Studio, Michaël Kaeser, Valais, Switzerland.",
        "confidentialite": "Privacy", "suppression": "Delete my data",
        "recuTitle": "The Sergeant has orders for you", "recuDesc": "Someone who cares about you sent the Sergeant. Open and listen.",
        "recuTitre": "Mission order", "recuRef": "Ref. BL-07", "recuPour": "For the attention of",
        "recuIntro": "Someone who cares about you sent the Sergeant. Listen to your order until the end.",
        "recuMotifLabel": "Reason", "recuAide": "Turn the sound up, soldier.",
        "recuSuiteTitre": "Now what?", "recuSuiteTexte": "Sign your mobilization order: you'll get an email the day the app launches.",
        "recuRenvoyer": "Send the Sergeant to someone else", "recuDecouvrir": "Discover the app",
        "js": {
            "erreurEmail": "That address doesn't work. Check your email.", "erreurReseau": "No connection. Try again in a moment.",
            "recrueOk": "Recruit registered. On D-Day, the Sergeant is coming for you.", "empreinteSigne": "Enlisted", "empreinteRecu": "Order received",
            "voteIos": "On iPhone? Vote for the iOS version",
            "voteIosOk": "iPhone vote counted. Leave your email just above: we'll let you know when the iPhone version is out.",
            "recrueOkIos": "Recruit registered. We'll let you know when the iPhone version is out.",
            "voteIosFait": "iPhone vote counted. You'll hear from us when the iPhone version is out.",
            "copie": "Link copied.", "copieManuelle": "Copy the link above by hand.",
            "waNom": "{n}, the Sergeant has orders for you:", "waSans": "The Sergeant has orders for you:",
            "partageTitre": "Orders from the Sergeant", "soldat": "Soldier",
        },
    },
}

# ─────────── Après la sortie sur Google Play (PLAY_EN_LIGNE = True) ───────────
# Le compte à rebours et la liste d'attente laissent la place au bouton Google Play ; le vote iPhone reste.
SORTIE_TXT = {
    "fr": {
        "desc": "Le Sergent Noclope, un sergent instructeur dans ta poche pour arrêter de fumer ou de vapoter : 365 ordres vocaux, des appels vidéo quand tu craques, un SOS contre les envies et zéro pitié. Sur Google Play, pour Android.",
        "dispoGros": "Disponible", "dispo": "sur Google Play, pour Android.",
        "barreCta": "Télécharger l'appli", "barreCtaCourt": "Installer",
        "playBouton": "Télécharger sur Google Play",
        "playMini": "Gratuit à installer. Le programme complet s'essaie 7 jours.",
        "recuSuiteTexte": "Le Sergent t'attend sur Google Play : télécharge l'appli et signe ton premier ordre.",
    },
    "en": {
        "desc": "Sergeant Noclope, a drill sergeant in your pocket to quit smoking or vaping: 365 voiced orders, video calls when you crack, a craving SOS and zero mercy. On Google Play for Android.",
        "dispoGros": "Out now", "dispo": "on Google Play, for Android.",
        "barreCta": "Get the app", "barreCtaCourt": "Get it",
        "playBouton": "Get it on Google Play",
        "playMini": "Free to install. The full program comes with a 7-day free trial.",
        "recuSuiteTexte": "The Sergeant is waiting on Google Play: get the app and sign your first order.",
    },
}
FAQ_SORTIE = {
    "fr": {
        "Quand sort l'appli ?": ("Où trouver l'appli ?", "Sur Google Play, pour Android. Elle est gratuite à installer, et le programme complet s'essaie 7 jours."),
        "Et sur iPhone ?": ("Et sur iPhone ?", "Pour l'instant, l'appli existe uniquement sur Android. Tu es sur iPhone ? Vote pour la version iOS en haut de la page : plus il y a de votes, plus elle arrive vite."),
    },
    "en": {
        "When does the app launch?": ("Where do I get the app?", "On Google Play, for Android. It's free to install, and the full program comes with a 7-day free trial."),
        "What about iPhone?": ("What about iPhone?", "For now, the app is on Android only. On iPhone? Vote for the iOS version at the top of the page: the more votes, the sooner it comes."),
    },
}
if PLAY_EN_LIGNE:
    for _l, _maj in SORTIE_TXT.items():
        TXT[_l].update(_maj)
        TXT[_l]["faq"] = [FAQ_SORTIE[_l].get(q, (q, r)) for q, r in TXT[_l]["faq"]]
    # Plus de champ e-mail sous le vote iPhone : le message ne renvoie plus vers la liste d'attente.
    TXT["fr"]["js"]["voteIosOk"] = "Vote iPhone compté. Plus il y a de votes, plus la version iPhone arrive vite."
    TXT["en"]["js"]["voteIosOk"] = "iPhone vote counted. The more votes, the sooner the iPhone version comes."


def lien_play(l, ou):
    """Lien Google Play dans la langue de la page, avec sa provenance (Play Console : Acquisition, campagnes UTM)."""
    return f"{PLAY_URL}&hl={l}&referrer={quote(f'utm_source=site&utm_medium={ou}', safe='')}"


def appliquer_typo(d):
    if isinstance(d, str):
        return typo_fr(d)
    if isinstance(d, list):
        return [appliquer_typo(x) for x in d]
    if isinstance(d, tuple):
        return tuple(appliquer_typo(x) for x in d)
    if isinstance(d, dict):
        return {k: (v if k in ("chemin", "autre", "autreChemin", "locale", "recuChemin", "nvGuideChemin", "prixDefaut", "emailPlaceholder") else appliquer_typo(v)) for k, v in d.items()}
    return d


# ─────────── Nouvel An (nouvelan.py) : compte à rebours, offre −20 % et guide du 1er janvier ───────────
VIDEO_NV = "nouvel-an-v1"      # site/video/nouvel-an-v1.mp4 (en français) ; sans le fichier, le Sergent en photo
if habillage.ACTIF:
    TXT["fr"].update({
        "nvJjTitre": "Le jour J tombe dans", "nvJjAvant": "Jour J : ", "nvJjDate": "vendredi 1er janvier 2027", "nvJjApres": ", à minuit.",
        "nvJjFiniGros": "C'est maintenant, soldat.", "nvJjFini": "Installe l'appli et signe ton premier ordre.",
        "nvUnites": ["jours", "heures", "minutes", "secondes"],
        "nvGuide": "Ton plan pour le 1er janvier", "nvGuideChemin": "/guide/arreter-de-fumer-1er-janvier", "nvVoirOffre": "−20 % jusqu'au 15 janvier",
        "nvTitre": "Ta résolution, sans pitié", "nvChapeau": "Les autres auront oublié la leur dans dix jours. Toi, t'auras le Sergent sur le dos pendant douze mois.",
        "nvAltVideo": "Vidéo du Nouvel An : « Bonne année, larve ! » Le Sergent te souhaite la bonne année, à sa façon.", "nvLire": "Lire la vidéo",
        "nvAltImage": "Le Sergent au garde-à-vous, en salut militaire.",
        "nvOrdreTitre": "Ordre spécial du Nouvel An", "nvOrdreRef": "Réf. PN-0101",
        "nvRabaisTampon": "−20 %", "nvRabais": "Offre Nouvel An : −20 % sur le Programme 12 mois, jusqu'au 15 janvier.",
        "nvInfos": [
            ("Prix", "31.92\u00a0CHF au lieu de 39.90\u00a0CHF (31,99\u00a0€ au lieu de 39,99\u00a0€), en paiement unique, sans abonnement."),
            ("Pour qui", "Pour toi, ou à offrir à un proche qui fume."),
            ("Où", "Dans l'appli, sur Google Play."),
        ],
        "nvEtapesTitre": "Offrir le programme",
        "nvEtapes": [
            "Dans l'appli, touche « Pour offrir » : son prénom, le tien et ton message.",
            "Choisis quand la carte s'ouvre : tout de suite, ou à la date de ton choix.",
            "Envoie-lui le lien, ou imprime la carte avec son code QR.",
            "Le jour venu, la carte s'ouvre et lui donne son code : 12 mois avec le Sergent.",
        ],
        "nvNote": "Le prénom et le message voyagent chiffrés dans le lien : ils ne sont jamais enregistrés sur nos serveurs. Offrir le programme reste possible toute l'année ; le rabais s'arrête le 15 janvier.",
        "nvBouton": "Télécharger sur Google Play",
    })
    TXT["en"].update({
        "nvJjTitre": "D-Day is in", "nvJjAvant": "D-Day: ", "nvJjDate": "Friday, January 1, 2027", "nvJjApres": ", at midnight.",
        "nvJjFiniGros": "It starts now, soldier.", "nvJjFini": "Install the app and sign your first order.",
        "nvUnites": ["days", "hours", "minutes", "seconds"],
        "nvGuide": "Your plan for January 1", "nvGuideChemin": "/en/quit-smoking-new-year", "nvVoirOffre": "20% off until January 15",
        "nvTitre": "Your resolution, zero mercy", "nvChapeau": "Everyone else will have forgotten theirs in ten days. You'll have the Sergeant on your back for twelve months.",
        "nvAltImage": "The Sergeant standing at attention, saluting.",
        "nvOrdreTitre": "Special New Year order", "nvOrdreRef": "Ref. PN-0101",
        "nvRabaisTampon": "−20%", "nvRabais": "New Year offer: 20% off the 12-Month Program, until January 15.",
        "nvInfos": [
            ("Price", "US$31.99 instead of US$39.99, one-time payment, no subscription. Google Play shows the price in your currency."),
            ("For whom", "For you, or as a gift for someone who smokes."),
            ("Where", "In the app, on Google Play."),
        ],
        "nvEtapesTitre": "Give the program",
        "nvEtapes": [
            "In the app, tap the gift option: their first name, yours and your message.",
            "Choose when the card opens: right away, or on the date you pick.",
            "Send them the link, or print the card with its QR code.",
            "On the day, the card opens and gives them their code: 12 months with the Sergeant.",
        ],
        "nvNote": "The name and message travel encrypted inside the link: they are never stored on our servers. You can give the program all year round; the discount ends on January 15.",
        "nvBouton": "Get it on Google Play",
    })

TXT["fr"] = appliquer_typo(TXT["fr"])


def tete(d, l, titre, desc, chemin, noindex=False, extra="", og=None, alt=None):
    og = og or f"og-{l}-v2"
    autres = alt if alt is not None else f'<link rel="alternate" hreflang="fr" href="{BASE}/"><link rel="alternate" hreflang="en" href="{BASE}/en"><link rel="alternate" hreflang="x-default" href="{BASE}/">' if not noindex else ""
    robots = '<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="max-image-preview:large">'
    return f"""<!doctype html>
<html lang="{l}"{f' class="{habillage.CLASSE}"' if habillage.ACTIF else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titre)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{BASE}{chemin}">
{autres}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e('Opération Poumons Noirs' if l == 'fr' else 'Operation Black Lungs')}">
<meta property="og:title" content="{e(titre)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{BASE}/img/{og}.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:url" content="{BASE}{chemin}">
<meta property="og:locale" content="{d['locale']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#070707">
<link rel="icon" href="/favicon-v2.png" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="/apple-touch-icon-v2.png">
<link rel="preload" href="/fonts/stardos-stencil-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/courier-prime-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css?v=6">
{habillage.tete()}
{extra}
</head>"""


def barre(d, l, avec_sections=True, liens=None):
    sections = ""
    if avec_sections:
        guide = f'<a href="/guide">{e(d["navGuide"])}</a>' if "navGuide" in d else ""
        sections = f"""<div class="liens-sections"><a href="#programme">{e(d['navProgramme'])}</a><a href="#pertes-section">{e(d['navCalcul'])}</a><a href="#mission-section">{e(d['navMission'])}</a><a href="#medias">{e(d['navMedias'])}</a>{guide}</div>"""
    elif liens:
        sections = '<div class="liens-sections">' + "".join(f'<a href="{h}">{e(t)}</a>' for h, t in liens) + "</div>"
    return f"""<header class="barre"><div class="cadre">
<a class="marque" href="{d['chemin']}"><img src="/img/icone-96-v2.webp" alt="" width="38" height="38"><span>{e(d['marque'])}</span></a>
<nav aria-label="{e(d['navLabel'])}">{sections}<a class="langue" href="{d['autreChemin']}" lang="{d['autre']}" hreflang="{d['autre']}" aria-label="{e(d['autreLangue'])}"><span class="langue-long" aria-hidden="true">{e(d['autreLangue'])}</span><span class="langue-court" aria-hidden="true">{d['langueCourt']}</span></a><a class="bouton bouton-barre" href="{e(lien_play(l, 'barre')) if PLAY_EN_LIGNE else ('' if avec_sections else d['chemin']) + '#signer'}" aria-label="{e(d['barreCta'])}"><span class="cta-long" aria-hidden="true">{e(d['barreCta'])}</span><span class="cta-court" aria-hidden="true">{e(d['barreCtaCourt'])}</span></a></nav>
</div></header>"""


def bloc_play(d, l, ou):
    """Après la sortie : le bouton Google Play à la place de la liste d'attente ; le vote pour l'iPhone reste."""
    return f"""<div class="play">
<a class="bouton bouton-play" href="{e(lien_play(l, ou))}">{e(d['playBouton'])}</a>
<p class="mini">{e(d['playMini'])}</p>
<div class="vote-ios"><button class="vote-ios-bouton" type="button" data-vote-ios aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6.5" y="2.5" width="11" height="19" rx="2.6" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M10.5 18.6h3" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg><span>{e(d['js']['voteIos'])}</span></button></div>
</div>"""


def form_signature(d, source):
    return f"""<form class="signature" data-recrue="{source}" novalidate>
<div class="signature-ligne">
<label class="champ"><span class="champ-label">{e(d['signatureLabel'])}</span><input type="email" name="email" autocomplete="email" placeholder="{e(d['emailPlaceholder'])}" required></label>
<button class="bouton" type="submit">{e(d['signer'])}</button>
</div>
<p class="message" role="status" aria-live="polite"></p>
<p class="mini">{e(d['signatureMini'])}</p>
<div class="vote-ios"><button class="vote-ios-bouton" type="button" data-vote-ios aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6.5" y="2.5" width="11" height="19" rx="2.6" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M10.5 18.6h3" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg><span>{e(d['js']['voteIos'])}</span></button></div>
</form>"""


def pied(d):
    return f"""<footer class="pied"><div class="cadre">
<p>{e(d['pied'])}</p>
<nav aria-label="{e(d['confidentialite'])}">{'<a href="/guide">Le guide du Sergent</a><a href="/guide/arreter-de-fumer-1er-janvier">Arrêter le 1er janvier</a><a href="/ecrase-clopes">Écrase-Clopes</a><a href="/calculateur">Calculateur</a>' if d['locale'] == 'fr_FR' else '<a href="/en/quit-smoking-new-year">Quit on January 1</a>'}<a href="/privacy{'#en' if d['locale'] == 'en_US' else ''}">{e(d['confidentialite'])}</a><a href="/suppression{'#en' if d['locale'] == 'en_US' else ''}">{e(d['suppression'])}</a><a href="mailto:contact@swissdigitalstudio.ch">contact@swissdigitalstudio.ch</a><a href="{d['autreChemin']}" lang="{d['autre']}">{e(d['autreLangue'])}</a></nav>
</div></footer>"""


def script_textes(d, avec_motifs=False):
    js = dict(d["js"])
    if avec_motifs:
        js["motifs"] = d["motifs"]
    return f'<script id="textes" type="application/json">{json.dumps(js, ensure_ascii=False)}</script>\n<script src="/site.js?v=8" defer></script>'


def compte_a_rebours(d, l):
    """Compte à rebours jusqu'au jour J. site.js le fait tourner ; sans JavaScript, seule la date reste."""
    if habillage.ACTIF:      # jusqu'à la fin de l'offre : le 1er janvier ; ensuite, « Disponible »
        blocs = '<span class="jour-j-sep" aria-hidden="true">:</span>'.join(
            f'<span class="jour-j-bloc"><b data-u="{u}">00</b><span>{e(nom)}</span></span>' for u, nom in zip("jhms", d["nvUnites"]))
        return f"""<div class="jour-j nv" data-lancement="{habillage.JOUR_J}">
<p class="jour-j-titre">{e(d['nvJjTitre'])}</p>
<div class="jour-j-chiffres" role="timer">{blocs}</div>
<p class="jour-j-fini"><b>{e(d['nvJjFiniGros'])}</b> {e(d['nvJjFini'])}</p>
<p class="jour-j-date">{e(d['nvJjAvant'])}<time datetime="2027-01-01">{e(d['nvJjDate'])}</time>{e(d['nvJjApres'])}</p>
<p class="nv-liens"><a class="bouton" href="{d['nvGuideChemin']}">{e(d['nvGuide'])}</a><a href="#nouvel-an">{e(d['nvVoirOffre'])}</a></p>
</div>
<div class="nv-hors"><div class="jour-j fini"><p class="jour-j-fini"><b>{e(d["dispoGros"])}</b> {e(d["dispo"])}</p></div></div>"""
    if PLAY_EN_LIGNE:
        return f'<div class="jour-j fini"><p class="jour-j-fini"><b>{e(d["dispoGros"])}</b> {e(d["dispo"])}</p></div>'
    cible = datetime(LANCEMENT.year, LANCEMENT.month, LANCEMENT.day, tzinfo=ZoneInfo("Europe/Zurich")).isoformat()
    blocs = '<span class="jour-j-sep" aria-hidden="true">:</span>'.join(
        f'<span class="jour-j-bloc"><b data-u="{u}">00</b><span>{e(nom)}</span></span>' for u, nom in zip("jhms", d["jjUnites"]))
    return f"""<div class="jour-j" data-lancement="{cible}">
<p class="jour-j-titre">{e(d['jjTitre'])}</p>
<div class="jour-j-chiffres" role="timer">{blocs}</div>
<p class="jour-j-fini"><b>{e(d['jjFiniGros'])}</b> {e(d['jjFini'])}</p>
<p class="jour-j-date">{e(d['jjAvant'])}<time datetime="{LANCEMENT.isoformat()}">{e(date_longue(l))}</time>{e(d['jjApres'])}</p>
</div>"""


def section_pertes(d, avec_tete=True, lien=True):
    """Le calculateur « Combien t'as cramé ? » (accueil et page /calculateur)."""
    devises = "".join(f'<option value="{e(v)}">{e(t)}</option>' for v, t in d["devises"])
    tete_section = f'<div class="section-tete"><h2 id="pertes-titre">{e(d["calcTitre"])}</h2><p>{e(d["calcChapeau"])}</p></div>' if avec_tete else ""
    lien_bas = f'<p class="pertes-lien"><a href="/calculateur">{e(d["calcLien"])}</a></p>\n' if lien and "calcLien" in d else ""
    return f"""<section class="section sombre{'' if avec_tete else ' pertes-seule'}" id="pertes-section" {'aria-labelledby="pertes-titre"' if avec_tete else 'aria-label="Calculateur"'}>
<div class="cadre">
{tete_section}
<div class="pertes-grille">
<form class="feuille pertes-form" id="pertes">
<div class="feuille-tete"><span class="feuille-titre">{e(d['calcFeuille'])}</span><span class="feuille-ref">{e(d['calcRef'])}</span></div>
<div class="pertes-champs">
<label class="champ"><span class="champ-label">{e(d['parJour'])}</span><input name="parjour" type="number" inputmode="decimal" min="1" max="100" step="1" value="15"></label>
<div class="champ"><label class="champ-label" for="prix">{e(d['prixPaquet'])}</label><span class="prix-ligne"><input id="prix" name="prix" type="number" inputmode="decimal" min="0" step="0.05" value="{d['prixDefaut']}"><select name="devise" aria-label="{e(d['devise'])}">{devises}</select></span></div>
<label class="champ"><span class="champ-label">{e(d['parPaquet'])}</span><input name="parpaquet" type="number" inputmode="numeric" min="1" max="50" step="1" value="20"></label>
<label class="champ"><span class="champ-label">{e(d['annees'])}</span><input name="annees" type="number" inputmode="decimal" min="0" max="80" step="1" value="10"></label>
</div>
<button class="bouton" type="submit">{e(d['calculer'])}</button>
</form>
<div class="pertes-resultat" aria-live="polite">
<p class="pertes-vide" id="pertes-vide">{e(d['calcVide'])}</p>
<div id="pertes-resultat" hidden>
<p>{e(d['tuAsCrame'])}</p>
<p class="pertes-somme">0</p>
<ul class="pertes-details">
<li>{e(d['parAn'])} <strong data-r="an"></strong></li>
<li>{e(d['parMois'])} <strong data-r="mois"></strong></li>
<li>{e(d['clopesFumees'])} <strong data-r="clopes"></strong></li>
<li>{e(d['boutABout'])} <strong data-r="km"></strong></li>
</ul>
<div class="reaction">
<img class="reaction-visage" id="pertes-visage" src="/img/sergent/sourire-en-coin.webp" alt="" width="303" height="375" loading="lazy">
<div class="reaction-texte"><p>{e(d['reactionTexte'])}</p><button class="tampon tampon-petit" type="button" id="pertes-rejouer"><span>{e(d['reecouter'])}</span></button></div>
</div>
</div>
</div>
</div>
{lien_bas}</div>
</section>"""


def page_accueil(l, avec_jeu):
    d = TXT[l]
    jsonld = [
        {"@context": "https://schema.org", "@type": "MobileApplication", "name": "Opération Poumons Noirs" if l == "fr" else "Operation Black Lungs",
         "alternateName": ["Black Lungs" if l == "fr" else "Opération Poumons Noirs", "Sergent Noclope"], "operatingSystem": "Android",
         "applicationCategory": "HealthApplication", "inLanguage": ["fr", "en"], "description": d["desc"],
         "image": f"{BASE}/img/og-{l}-v2.jpg", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CHF"},
         "sameAs": ["https://www.youtube.com/@SergentNoClope"],
         "publisher": {"@type": "Organization", "name": "Swiss Digital Studio", "url": "https://www.swissdigitalstudio.ch"}, "url": BASE + d["chemin"],
         **({"downloadUrl": PLAY_URL, "installUrl": PLAY_URL} if PLAY_EN_LIGNE else {})},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in d["faq"]]},
    ]
    extra = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in jsonld)
    v = "v2"      # accueil-*-noel.webp : le Sergent avec le bonnet, pour décembre
    extra = (f'<link rel="preload" as="image" href="/img/sergent/accueil-mobile-{v}.webp" type="image/webp" media="(max-width: 1199px)" fetchpriority="high">'
             f'<link rel="preload" as="image" imagesrcset="/img/sergent/accueil-1400-{v}.webp 1400w, /img/sergent/accueil-2330-{v}.webp 2330w" imagesizes="1500px" type="image/webp" media="(min-width: 1200px)" fetchpriority="high">' + extra)
    liens_prog = d.get("progLiens", {})
    prog = "".join(f"<li><h3>{e(t)}</h3><p>{e(p)}</p>" + "".join(f'<a class="prog-lien" href="{h}">{e(x)}</a>' for h, x in liens_prog.get(i, [])) + "</li>"
                   for i, (t, p) in enumerate(d["prog"]))
    def tel(i): return f'<div class="telephone"><img src="/img/{l}/capture_{i}-v3.webp" alt="{e(d["captures"][i-1])}" width="540" height="960" loading="lazy"></div>'
    appel = (f'<div class="telephone"><video data-boucle autoplay muted loop playsinline preload="metadata" width="540" height="960" poster="/video/appel-sergent-{l}.webp" '
             f'aria-label="{e(d["altAppel"])}"><source src="/video/appel-sergent-{l}.mp4" type="video/mp4"></video></div>')
    phones = tel(2) + appel + tel(4)
    motifs = "".join(
        f'<label class="motif"><input type="radio" name="motif" value="{m}"{" checked" if m == "lundi" else ""}><span class="case" aria-hidden="true"></span><span>{e(d["motifs"][m])}</span></label>'
        for m in MOTIFS)
    captures = "".join(f'<img src="/img/{l}/capture_{i}-v3.webp" alt="{e(d["captures"][i-1])}" width="540" height="960" loading="lazy" role="listitem">' for i in range(1, 9))
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(r)}</p></details>" for q, r in d["faq"])
    noms_videos = ["sergent-toi-oui-toi", "sergent-debout"]
    videos_sergent = "\n".join(
        f'<figure class="video"><video controls preload="none" playsinline poster="/video/{f}.webp"><source src="/video/{f}.mp4" type="video/mp4"></video><figcaption>{e(t)}</figcaption></figure>'
        for f, t in zip([n + "-v4" for n in noms_videos], d["videosSergent"]))
    jeu = ""
    if avec_jeu:
        jeu = f"""
<section class="section sombre" id="jeu" aria-labelledby="jeu-titre">
<div class="cadre jeu-grille">
<div class="jeu-gauche">
<div class="section-tete"><h2 id="jeu-titre">{e(d['jeuTitre'])}</h2><p>{e(d['jeuChapeau'])}</p>{f'<p class="jeu-lien"><a href="/ecrase-clopes">{e(d["jeuLien"])}</a></p>' if "jeuLien" in d else ""}</div>
<img class="jeu-sergent" src="/img/sergent/ecrase.webp" alt="{e(d['altEcrase'])}" width="600" height="845" loading="lazy">
</div>
<div id="ecrase-clopes" class="jeu" data-lang="{l}"><p class="jeu-aide">{e(d['jeuSansJs'])}</p></div>
</div>
</section>"""
    noel = ""
    if "nvTitre" in d:
        infos = "".join(f"<dt>{e(t)}</dt><dd>{e(v)}</dd>" for t, v in d["nvInfos"])
        etapes = "".join(f"<li>{e(x)}</li>" for x in d["nvEtapes"])
        if l == "fr" and os.path.exists(os.path.join(SORTIE, "video", VIDEO_NV + ".mp4")):
            visuel = f"""<div class="noel-video" data-teaser>
<video controls playsinline preload="none" width="720" height="1280" poster="/video/{VIDEO_NV}.webp" aria-label="{e(d['nvAltVideo'])}"><source src="/video/{VIDEO_NV}.mp4" type="video/mp4"></video>
<button class="tampon teaser-lire" type="button" hidden><span><span class="tampon-icone" aria-hidden="true">&#9654;</span>{e(d['nvLire'])}</span></button>
</div>"""
        else:
            visuel = f'<img class="nv-visuel" src="/img/sergent/salut.webp" alt="{e(d["nvAltImage"])}" width="420" height="394" loading="lazy">'
        noel = f"""
<section class="section noel nv" id="nouvel-an" aria-labelledby="nv-titre">
<div class="cadre noel-grille">
<div class="section-tete noel-tete"><h2 id="nv-titre">{e(d['nvTitre'])}</h2><p>{e(d['nvChapeau'])}</p></div>
{visuel}
<article class="feuille noel-ordre" aria-labelledby="nv-ordre-titre">
<div class="feuille-tete"><span class="feuille-titre" id="nv-ordre-titre">{e(d['nvOrdreTitre'])}</span><span class="feuille-ref">{e(d['nvOrdreRef'])}</span></div>
<p class="noel-rabais"><span class="noel-tampon" aria-hidden="true">{e(d['nvRabaisTampon'])}</span><strong>{e(d['nvRabais'])}</strong></p>
<dl>{infos}</dl>
<h3>{e(d['nvEtapesTitre'])}</h3>
<ol class="noel-etapes">{etapes}</ol>
<p class="noel-note">{e(d['nvNote'])}</p>
<a class="bouton" href="{e(lien_play(l, 'nouvelan')) if PLAY_EN_LIGNE else '#signer'}">{e(d['nvBouton'])}</a>
</article>
</div>
</section>"""
    medias_classe = "papier" if avec_jeu else "sombre"
    questions_classe = "sombre" if avec_jeu else "papier"
    return f"""{tete(d, l, d['title'], d['desc'], d['chemin'], extra=extra)}
<body>
<a class="visually-hidden" href="#titre">{'Aller au contenu' if l == 'fr' else 'Skip to content'}</a>
{habillage.html()}
{barre(d, l)}
<main>
<section class="ouverture" aria-labelledby="titre">
<picture class="ouverture-photo">
<source media="(max-width: 1199px)" srcset="/img/sergent/accueil-mobile-{v}.webp" type="image/webp">
<img src="/img/sergent/accueil-1400-{v}.webp" srcset="/img/sergent/accueil-1400-{v}.webp 1400w, /img/sergent/accueil-2330-{v}.webp 2330w" sizes="(min-width: 1200px) 1500px, 100vw" alt="{e(d['altSergent'])}" width="2330" height="1438" fetchpriority="high">
</picture>
<div class="cadre ouverture-grille">
<div class="ouverture-texte">
<h1 id="titre">{e(d['h1'])}</h1>
{compte_a_rebours(d, l)}
<p class="chapeau">{e(d['chapeau'])}</p>
</div>
<article class="feuille feuille-penchee" id="signer" aria-labelledby="ordre-titre">
<div class="feuille-tete"><span class="feuille-titre" id="ordre-titre">{e(d['ordreTitre'])}</span><span class="feuille-ref">{e(d['ordreRef'])}</span></div>
<p class="feuille-ligne">{e(d['ordreLigne'])}</p>
<div class="feuille-actions">
<button class="tampon" type="button" data-tampon="accueil_1,accueil_2,accueil_3" data-empreinte="{e(d['js']['empreinteRecu'])}"><span><span class="tampon-icone" aria-hidden="true">&#9654;</span>{e(d['ecouterOrdre'])}</span></button>
<p>{e(d['ecouterAide'])}</p>
</div>
{bloc_play(d, l, 'accueil') if PLAY_EN_LIGNE else form_signature(d, 'site')}
<div class="empreinte" aria-hidden="true"></div>
</article>
</div>
</section>
{noel}
<section class="section papier" id="programme" aria-labelledby="programme-titre">
<div class="cadre programme-grille">
<div>
<div class="section-tete"><h2 id="programme-titre">{e(d['progTitre'])}</h2><p>{e(d['progChapeau'])}</p></div>
<ul class="programme-liste">{prog}</ul>
<p class="avertissement">{e(d['progAvert'])}</p>
</div>
<figure class="telephones" aria-label="{e(d['capturesLabel'])}">{phones}</figure>
</div>
</section>

{section_pertes(d)}
<section class="section papier" id="mission-section" aria-labelledby="mission-titre">
<div class="cadre mission-grille">
<div class="section-tete">
<h2 id="mission-titre">{e(d['missionTitre'])}</h2>
<p>{e(d['missionChapeau'])}</p>
<p class="mission-exemple">{e(d['missionExemple'])}</p>
</div>
<form class="feuille" id="mission">
<div class="feuille-tete"><span class="feuille-titre">{e(d['missionFeuille'])}</span><span class="feuille-ref">{e(d['missionRef'])}</span></div>
<label class="champ"><span class="champ-label">{e(d['prenomLabel'])}</span><input name="prenom" maxlength="20" autocomplete="off" placeholder="{e(d['prenomPlaceholder'])}"></label>
<fieldset class="motifs"><legend>{e(d['motifLegend'])}</legend>{motifs}</fieldset>
<div class="mission-boutons">
<button class="bouton bouton-trait" type="button" id="mission-ecouter">{e(d['ecouterMessage'])}</button>
<button class="bouton" type="submit">{e(d['preparerLien'])}</button>
</div>
<div class="mission-lien" id="mission-lien" hidden>
<span class="champ-label">{e(d['lienPret'])}</span>
<output id="mission-url"></output>
<div class="mission-boutons">
<a class="bouton" id="mission-wa" href="#" target="_blank" rel="noopener">{e(d['envoyerWa'])}</a>
<button class="bouton bouton-trait" type="button" id="mission-copier">{e(d['copierLien'])}</button>
<button class="bouton bouton-trait" type="button" id="mission-partager" hidden>{e(d['partager'])}</button>
</div>
<p class="message" id="mission-message" role="status" aria-live="polite"></p>
</div>
</form>
</div>
</section>
{jeu}
<section class="section {medias_classe}" id="medias" aria-labelledby="medias-titre">
<div class="cadre">
<div class="section-tete"><h2 id="medias-titre">{e(d['mediasTitre'])}</h2><p>{e(d['mediasChapeau'])}</p></div>
<div class="videos">
{videos_sergent}
<figure class="video"><video controls preload="none" playsinline poster="/video/leve-toi.webp"><source src="/video/leve-toi.mp4" type="video/mp4"></video><figcaption>{e(d['video1'])}</figcaption></figure>
<figure class="video"><video controls preload="none" playsinline poster="/video/sergent-de-poche.webp"><source src="/video/sergent-de-poche.mp4" type="video/mp4"></video><figcaption>{e(d['video2'])}</figcaption></figure>
</div>
<div class="captures" role="list" aria-label="{e(d['capturesLabel'])}">{captures}</div>
<div class="presse"><p>{e(d['presseTexte'])}</p><a class="bouton" href="/presse/poumons-noirs-dossier-presse.zip" download>{e(d['presseBouton'])}</a></div>
</div>
</section>

<section class="section {questions_classe}" id="questions" aria-labelledby="questions-titre">
<div class="cadre">
<div class="section-tete"><h2 id="questions-titre">{e(d['faqTitre'])}</h2></div>
<div class="questions">{faq}{f'<p class="questions-lien"><a href="/guide">{e(d["faqGuide"])}</a></p>' if "faqGuide" in d else ""}<p class="questions-lien"><a href="/privacy{'#en' if l == 'en' else ''}">{e(d['faqLien'])}</a></p></div>
</div>
</section>
</main>
{pied(d)}
{script_textes(d)}
{'<script src="/jeu.js?v=2" defer></script>' if avec_jeu else ''}
</body>
</html>
"""


def page_recu(l):
    d = TXT[l]
    return f"""{tete(d, l, d['recuTitle'], d['recuDesc'], d['recuChemin'], noindex=True, og=f"og-ordre-{l}-v2", extra='<link rel="preload" as="image" href="/img/sergent/crie.webp">')}
<body data-page="recu">
{habillage.html()}
{barre(d, l, avec_sections=False)}
<main class="recu">
<div class="cadre">
<div class="recu-dossier">
<img class="recu-sergent" id="recu-visage" src="/img/sergent/pointe.webp" alt="" width="384" height="373">
<article class="feuille" aria-labelledby="recu-nom">
<div class="feuille-tete"><span class="feuille-titre">{e(d['recuTitre'])}</span><span class="feuille-ref">{e(d['recuRef'])}</span></div>
<p>{e(d['recuPour'])}</p>
<h1 class="recu-nom" id="recu-nom">{e(d['js']['soldat'])}.</h1>
<p>{e(d['recuIntro'])}</p>
<dl><dt>{e(d['recuMotifLabel'])}</dt><dd id="recu-motif"></dd></dl>
<div class="feuille-actions">
<button class="tampon" type="button" id="recu-ecouter" aria-pressed="false"><span><span class="tampon-icone" aria-hidden="true">&#9654;</span>{e(d['ecouterOrdre'])}</span></button>
<p>{e(d['recuAide'])}</p>
</div>
<div class="recu-suite" id="recu-suite" hidden>
<p><strong>{e(d['recuSuiteTitre'])}</strong> {e(d['recuSuiteTexte'])}</p>
{bloc_play(d, l, 'ordre') if PLAY_EN_LIGNE else form_signature(d, 'ordre')}
<div class="recu-liens"><a href="{d['chemin']}#mission-section">{e(d['recuRenvoyer'])}</a><a href="{d['chemin']}">{e(d['recuDecouvrir'])}</a></div>
</div>
<div class="empreinte" aria-hidden="true"></div>
</article>
</div>
</div>
</main>
{pied(d)}
{script_textes(d, avec_motifs=True)}
</body>
</html>
"""


def ecrire_sw_jeu(page):
    """Service worker de /ecrase-clopes : la page du jeu se rouvre et se joue sans réseau.
    Liste des fichiers tirée de la page elle-même ; la version change quand l'un d'eux change."""
    import hashlib
    fichiers = sorted(set(re.findall(r'(?:src|href)="(/[^"#]+?\.(?:css|js|webp|png|woff2)(?:\?v=\d+)?)"', page)))
    css = open(os.path.join(SORTIE, "style.css"), encoding="utf-8").read()
    fichiers = ["/ecrase-clopes"] + sorted(set(fichiers + re.findall(r'url\("(/fonts/[^"]+\.woff2)"\)', css)))
    h = hashlib.sha1(page.encode())
    for f in fichiers[1:]:
        with open(os.path.join(SORTIE, f.split("?")[0].lstrip("/")), "rb") as fl:
            h.update(fl.read())
    sw = f"""/* Écrase-Clopes hors ligne : garde la page du jeu et ce qu'il lui faut. Généré par build.py, ne pas modifier à la main. */
const CACHE = "ecrase-clopes-{h.hexdigest()[:10]}";
const PAGE = "/ecrase-clopes";
const FICHIERS = {json.dumps(fichiers)};

self.addEventListener("install", (ev) => {{
  ev.waitUntil(caches.open(CACHE).then((c) => c.addAll(FICHIERS)).then(() => self.skipWaiting()));
}});

self.addEventListener("activate", (ev) => {{
  ev.waitUntil(caches.keys()
    .then((cles) => Promise.all(cles.filter((k) => k.startsWith("ecrase-clopes-") && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
}});

self.addEventListener("fetch", (ev) => {{
  const r = ev.request, url = new URL(r.url);
  if (r.method !== "GET" || url.origin !== location.origin) return;
  if (r.mode === "navigate") {{
    // La page d'abord sur le réseau (toujours à jour), la copie gardée si on est hors ligne.
    ev.respondWith(fetch(r).then((rep) => {{
      if (rep.ok && url.pathname === PAGE) {{ const copie = rep.clone(); caches.open(CACHE).then((c) => c.put(PAGE, copie)); }}
      return rep;
    }}).catch(() => caches.match(PAGE)));
    return;
  }}
  // Le reste : la copie gardée d'abord ; les sons et images sont gardés au passage, pour la partie suivante.
  ev.respondWith(caches.match(r).then((deja) => deja || fetch(r).then((rep) => {{
    if (rep.ok && /^\\/(audio|img|fonts)\\//.test(url.pathname)) {{ const copie = rep.clone(); caches.open(CACHE).then((c) => c.put(r, copie)); }}
    return rep;
  }})));
}});
"""
    with open(os.path.join(SORTIE, "sw-jeu.js"), "w", encoding="utf-8") as f:
        f.write(sw)


def main():
    MAJ = __import__("datetime").date.today().isoformat()
    avec_jeu = os.path.exists(os.path.join(SORTIE, "jeu.js"))
    fichiers = {
        "index.html": page_accueil("fr", avec_jeu),
        "en.html": page_accueil("en", avec_jeu),
        "ordre.html": page_recu("fr"),
        "order.html": page_recu("en"),
        "robots.txt": f"User-agent: *\nAllow: /\nDisallow: /ordre\nDisallow: /order\nDisallow: /r/\nSitemap: {BASE}/sitemap.xml\n",
        "sitemap.xml": f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
<url><loc>{BASE}/</loc><lastmod>{MAJ}</lastmod><xhtml:link rel="alternate" hreflang="fr" href="{BASE}/"/><xhtml:link rel="alternate" hreflang="en" href="{BASE}/en"/></url>
<url><loc>{BASE}/en</loc><lastmod>{MAJ}</lastmod><xhtml:link rel="alternate" hreflang="fr" href="{BASE}/"/><xhtml:link rel="alternate" hreflang="en" href="{BASE}/en"/></url>
<url><loc>{BASE}/privacy</loc><lastmod>{MAJ}</lastmod></url>
{__import__('guide').sitemap(BASE)}</urlset>
""",
    }
    import guide
    fichiers.update(guide.pages(sys.modules[__name__]))
    for nom, contenu in fichiers.items():
        os.makedirs(os.path.dirname(os.path.join(SORTIE, nom)), exist_ok=True)
        with open(os.path.join(SORTIE, nom), "w", encoding="utf-8") as f:
            f.write(contenu)
    if "ecrase-clopes.html" in fichiers:
        ecrire_sw_jeu(fichiers["ecrase-clopes.html"])
    print("Construit :", ", ".join(fichiers), "| jeu :", avec_jeu)


if __name__ == "__main__":
    main()
