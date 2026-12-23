from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, white
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, KeepTogether, PageBreak)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

D = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", D + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DV-B", D + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DV-I", D + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("DV-BI", D + "DejaVuSans-BoldOblique.ttf"))
addMapping("DV", 0, 0, "DV"); addMapping("DV", 1, 0, "DV-B")
addMapping("DV", 0, 1, "DV-I"); addMapping("DV", 1, 1, "DV-BI")

OUT = "/mnt/user-data/outputs/Guide_Soutenance_Taman_Pro_GoToMarket.pdf"

NAVY = HexColor("#0B2028"); MINT = HexColor("#A6EEE3"); GREEN = HexColor("#1C665C")
INK = HexColor("#182B30"); GRAY = HexColor("#F2F5F5"); LINE = HexColor("#D5DEDE")
RED = HexColor("#B42318"); LRED = HexColor("#FEF3F2"); AMB = HexColor("#B54708")
LAMB = HexColor("#FFFAEB"); LGREEN = HexColor("#E8F5F2"); BLUE = HexColor("#175CD3")
LBLUE = HexColor("#EFF4FF")

W, H = A4
CW = W - 3.4 * cm

def S(n, **k):
    base = dict(fontName="DV", fontSize=9.5, leading=14, textColor=INK)
    base.update(k); return ParagraphStyle(n, **base)

sBody = S("b", alignment=TA_JUSTIFY, spaceAfter=4)
sBul = S("bul", leftIndent=12, firstLineIndent=-9, spaceAfter=2.5)
sSmall = S("sm", fontSize=8, leading=11, textColor=HexColor("#5B6B70"))
sSpeech = S("sp", fontName="DV-I", fontSize=9.8, leading=15.5, alignment=TA_JUSTIFY,
            textColor=HexColor("#0B2A4A"), spaceAfter=5)
sH = S("h", fontName="DV-B", fontSize=9, textColor=GREEN, spaceBefore=8, spaceAfter=4)
sQ = S("q", fontName="DV-B", textColor=RED, spaceBefore=6, spaceAfter=2)
sA = S("a", leftIndent=10, alignment=TA_JUSTIFY, spaceAfter=4)
sCell = S("c", fontSize=8.6, leading=12)
sCellB = S("cb", fontName="DV-B", fontSize=8.6, leading=12)
sCellH = S("ch", fontName="DV-B", fontSize=8.6, leading=12, textColor=white)

def P(t, s=sBody): return Paragraph(t, s)
def sp(h=6): return Spacer(1, h)

def banner(kicker, title, color=NAVY):
    t = Table([[P(kicker, S("k", fontName="DV-B", fontSize=8, textColor=MINT)),],
               [P(title, S("t", fontName="DV-B", fontSize=15, leading=20, textColor=white))]],
              colWidths=[CW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), color),
                           ("LEFTPADDING", (0, 0), (-1, -1), 14),
                           ("TOPPADDING", (0, 0), (0, 0), 10),
                           ("BOTTOMPADDING", (0, 1), (0, 1), 12)]))
    return t

def box(items, bg, bar, label=None, lc=None):
    rows = []
    if label:
        rows.append([P(label, S("l", fontName="DV-B", fontSize=8, textColor=lc or bar))])
    rows += [[i] for i in items]
    t = Table(rows, colWidths=[CW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, bar),
                           ("LEFTPADDING", (0, 0), (-1, -1), 12),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 3),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t

def speech(label, paras):
    return box([P(p, sSpeech) for p in paras], LBLUE, BLUE, label)

def keep(items):
    return box([P("• " + i, sBul) for i in items], LGREEN, GREEN, "À RETENIR")

def table(head, rows, widths, hbg=NAVY, zebra=True):
    data = [[P(h, sCellH) for h in head]]
    for r in rows:
        data.append([P(c, sCellB if j == 0 else sCell) for j, c in enumerate(r)])
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), hbg), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("GRID", (0, 0), (-1, -1), 0.4, LINE), ("TOPPADDING", (0, 0), (-1, -1), 4),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (-1, -1), 5)]
    if zebra:
        for i in range(1, len(data)):
            if i % 2 == 0: st.append(("BACKGROUND", (0, i), (-1, i), GRAY))
    t.setStyle(TableStyle(st)); return t

def qa(q, a):
    return KeepTogether([P("Q : " + q, sQ), P(a, sA)])

def footer(c, d):
    c.saveState(); c.setFont("DV", 7.5); c.setFillColor(HexColor("#5B6B70"))
    c.drawString(1.7 * cm, 1.1 * cm, "Taman Pro · Guide de soutenance · Go-to-market · EIGSI 2026")
    c.drawRightString(W - 1.7 * cm, 1.1 * cm, str(d.page)); c.restoreState()

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=1.7 * cm, rightMargin=1.7 * cm,
                        topMargin=1.5 * cm, bottomMargin=1.8 * cm,
                        title="Guide de soutenance Taman Pro - Go-to-market", author="Wassim Ksyar")
st = []

# ───────── PAGE 1 ─────────
st += [banner("SOUTENANCE · PROJET INNOVATION & ENTREPRENEURIAT", "Taman Pro — Ton guide Go-to-Market"), sp(8)]
st.append(P("J'ai pris comme <b>ta partie les slides 10, 11 et 14</b> (celles que tu m'as envoyées en capture) : "
            "Cible prioritaire, Positionnement face à la concurrence, Plan de lancement. Durée prévue : "
            "<b>environ 3 min 30</b> (≈ 1 min 10 par slide). Les slides 12, 13 et 15 sont résumées en fin de guide, "
            "car le jury posera des questions qui les croisent. Si ta partie couvre d'autres slides, dis-le moi.", sBody))
st.append(sp(4))
st.append(box([
    P("<b>1. Les trois documents ne disent pas tous la même chose.</b> Le document « Go-to-Market » (7-8 déc.) est plus ancien "
      "que le rapport (9 déc.) et le deck. Sur la précision du modèle, la zone de lancement, le badge de prix et les coûts, "
      "<b>ne cite que les chiffres du deck et du rapport</b>. Détail page 2.", sBody),
    P("<b>2. Sois honnête sur ce qui n'existe pas encore :</b> aucun entretien ni sondage utilisateur n'a été mené, le badge de prix et "
      "l'assistant darija sont « prévus », les 5 Pros payants sont un <b>objectif</b>, pas un résultat.", sBody),
    P("<b>3. Phrase à connaître par cœur :</b> « Les particuliers créent l'offre, les garages paient pour l'audience que cette offre crée. »", sBody),
], LAMB, AMB, "LES 3 CHOSES À RETENIR CE SOIR"))
st.append(sp(8))

st.append(P("CHIFFRES DE TA PARTIE — À CONNAÎTRE PAR CŒUR", sH))
st.append(table(["Chiffre", "Signification", "Source"], [
    ["23 049", "annonces distinctes relevées par notre collecteur (Avito, Moteur.ma, Wandaloo, Kifal)", "Slide 10, rapport §3.1.1"],
    ["33,7 %", "part de Casablanca, soit environ 1 annonce sur 3 (Rabat 10,3 % ; Marrakech 7,7 % ; Agadir 6,3 % ; Tanger 6,0 %)", "Slide 10"],
    ["× 3,3", "Casablanca / Rabat (33,7 ÷ 10,3) : plus de trois fois Rabat", "Calcul"],
    ["36 %", "des annonces de professionnels sont à Casablanca (≈ 1 500 annonces pro sur 4 277)", "Slide 10, rapport §3.5.1"],
    ["5 Oui / 3 Prévu", "Taman Pro sur les 8 fonctionnalités de la slide 11", "Slide 11"],
    ["1 000 · 200 · 300 · 5", "estimations · inscrits · annonces en ligne · Pros payants à 3 mois", "Slide 14"],
    ["990 / 1 990 / 49", "Pro Essentiel / Pro Plus (MAD par mois) / Boost 7 jours (MAD)", "Slide 12"],
    ["44 600 MAD", "scénario <i>illustratif</i> : 20 × 990 + 10 × 1 990 + 100 × 49 (calcul vérifié)", "Slide 12"],
], [3.0 * cm, 10.2 * cm, CW - 13.2 * cm]))
st.append(sp(8))
st.append(P("AVANT DEMAIN (10 MIN)", sH))
for b in ["Ouvre <b>taman-pro-1.vercel.app</b> : teste /estimation et /offres (l'hébergeur gratuit peut mettre quelques secondes à se réveiller). "
          "Si tu veux une mini-démo, l'espace administrateur affiche les <b>indicateurs du plan de lancement face aux objectifs du mois 3</b> : c'est exactement ta slide 14.",
          "Mets-toi d'accord avec Ilyass (grille tarifaire, plan de lancement) et Aymen (préparation de la soutenance) sur les points de la page 2, "
          "pour que vous disiez tous les mêmes chiffres.",
          "Chronomètre-toi à voix haute une fois : 3 min 30 pour trois slides."]:
    st.append(P("• " + b, sBul))
st.append(PageBreak())

# ───────── PAGE 2 : INCOHÉRENCES ─────────
st += [banner("À RÉGLER AVANT LA SOUTENANCE", "Les incohérences entre deck, rapport et document Go-to-Market", RED), sp(6)]
st.append(P("Un jury qui a lu deux de ces documents peut te prendre en défaut. Voici ce que dit chaque document et <b>ce que tu dis</b>.", sBody))
rows = [
    ["Précision du modèle", "Deck/rapport : 74 927 annonces, <b>8,1 %</b> d'erreur médiane, 82,8 % à moins de 20 %, 85 tests",
     "Document GTM : ~64 000 annonces, <b>11 %</b>, 74 %, 23 tests", "Cite <b>8,1 %</b> et <b>85 tests</b> (rapport le plus récent)."],
    ["Zone de lancement", "Slide 10 : <b>Casablanca d'abord</b>", "Document GTM : « partout au Maroc », 60 garages démarchés dans 6 villes",
     "Dis <b>Casablanca d'abord</b>, extension après validation. Ne parle pas de lancement national."],
    ["Badge de prix", "Slides 6, 11, rapport : <b>prévu</b>", "Document GTM : « Fait : badges de prix » et pitch fondé dessus",
     "Dis <b>prévu</b> (feuille de route, mois 4+). Ne le présente pas comme livré."],
    ["Coûts", "Slide 12 : <b>0 MAD</b> d'infrastructure, « zéro budget »", "Document GTM : <b>6 000 MAD/mois</b> au lancement (marketing 3 500, hébergement 800, outils 700, terrain 1 000)",
     "« Le prototype coûte 0 MAD ; une exploitation commerciale demande des offres payantes » (Vercel gratuit = usage non commercial). Budget de lancement ≈ 6 000 MAD/mois."],
    ["Preuves utilisateurs", "Slide 16 : « tests utilisateurs <b>à élargir</b> »", "Rapport/document : <b>aucun</b> entretien ni sondage mené à ce jour",
     "Dis : « Aucun test utilisateur n'a encore eu lieu ; ils sont prévus en pré-lancement. »"],
    ["Grille tarifaire", "Slide 12 : 3 prix (990, 1 990, 49)", "Document GTM ajoute Boost 30 j à 119, tarif fondateur 690 (20 premiers garages), inspection 390/490",
     "Présente la grille du deck. Le reste = « idées en test pendant le pilote »."],
    ["Concurrents", "Slide 11 : Avito, Moteur.ma, Wandaloo", "Document GTM ajoute Kifal et Facebook/WhatsApp ; Moteur.ma a un outil « Cote Moteur »",
     "Prépare la réponse Q4 (page 7). La source de la slide est <b>datée de 2025</b> : dis « à notre dernière analyse »."],
    ["Taille des bases", "Slide 10 : <b>23 049</b> annonces", "Document GTM : 16 833 (oct. 2026) ; rapport : 16 015 pour l'entraînement",
     "Utilise <b>23 049</b> pour la répartition par ville. Si on te demande l'écart : bases extraites à des dates et avec des filtres différents."],
    ["Marché informel", "Slide 2 : <b>95 %</b> informel", "Document GTM : ~2 % seulement par un circuit organisé", "Dis <b>95 %</b> (slide 2)."],
]
st.append(table(["Sujet", "Deck / rapport", "Document Go-to-Market", "Ce que tu dis"], rows,
                [2.6 * cm, 4.5 * cm, 4.8 * cm, CW - 11.9 * cm], hbg=RED))
st.append(sp(6))
st.append(box([
    P("<b>Pas ta partie, à signaler à l'équipe :</b> (1) le logo diffère (deck : hexagone bleu nuit « TP » ; document : monogramme T dans un carré vert). "
      "(2) Slide 8 : 74 927 annonces d'entraînement, alors que le rapport donne 60 293 + 16 015 = 76 308. Probablement un filtrage final, "
      "mais la personne qui présente le modèle doit pouvoir l'expliquer. (3) 5 Pros payants × 990 MAD = 4 950 MAD/mois, "
      "<b>moins</b> que les 6 000 MAD de coûts : ne dis jamais que le mois 3 est rentable ; le document ne l'annonce qu'à partir du mois 4, sous hypothèses.", sBody)
], LAMB, AMB, "À VÉRIFIER"))
st.append(PageBreak())

# ───────── SLIDE 10 ─────────
st += [banner("SLIDE 10 · ≈ 1 MIN 10", "Cible prioritaire : Casablanca d'abord", GREEN), sp(6)]
st.append(P("CE QUE MONTRE LA SLIDE", sH))
st.append(P("Deux cibles à rôles différents : <b>vendeurs particuliers = acquisition</b> (ils créent l'offre ; l'estimation gratuite répond à « combien vaut ma voiture ? »), "
            "<b>garages indépendants = revenus</b> (stock à écouler, besoin de visibilité et de crédibilité). À droite : part des annonces collectées par ville. "
            "Question posée par la slide : pourquoi une seule ville ?", sBody))
st.append(speech("CE QUE TU DIS", [
    "« Notre cible a deux visages, avec deux rôles différents. D'abord les <b>vendeurs particuliers</b> : ce sont eux qui créent l'offre d'annonces, et sans annonces aucun acheteur ne vient. "
    "Notre produit d'appel, c'est l'estimation gratuite, sans même créer de compte : elle répond à leur question immédiate, « combien vaut ma voiture ? ». "
    "Ensuite les <b>garages indépendants</b> : eux ont un stock à écouler et un intérêt direct à gagner en visibilité et en crédibilité. Ce sont eux qui paient.",
    "Pourquoi <b>Casablanca d'abord</b> ? Sur les 23 049 annonces distinctes relevées par notre collecteur, un tiers, 33,7 %, sont à Casablanca : plus de trois fois Rabat, qui est deuxième avec 10,3 %. "
    "Et 36 % des annonces de professionnels y sont aussi. Se concentrer sur une seule ville nous donne un catalogue assez fourni pour que les alertes soient utiles, "
    "et nous permet de démarcher les garages en personne. »"]))
st.append(sp(5))
st.append(keep([
    "Le graphe mesure la <b>part des annonces collectées</b>, pas la part du marché réel : c'est un indicateur de densité d'offre sur quatre sites.",
    "Deux rôles : particuliers = <b>volume</b>, garages = <b>revenus</b>. Les particuliers sont gratuits, les garages paient.",
    "Raison n°1 de la ville unique : <b>densité</b> (alertes utiles). Raison n°2 : <b>démarchage physique</b> des garages.",
    "Le rapport ajoute : Casablanca est la capitale économique et le premier marché automobile du pays."]))
st.append(P("QUESTIONS PROBABLES", sH))
st += [qa("Votre graphe ne montre que les annonces de vos quatre sites. Casablanca est-elle vraiment le premier marché ?",
          "Vous avez raison : c'est la répartition des annonces que nous avons collectées, pas des ventes réelles. C'est un indicateur d'offre, "
          "et il est cohérent avec le poids économique de la ville. Nous le confirmerons pendant le pilote avec nos propres données d'inscription."),
       qa("Pourquoi ne pas lancer dans tout le Maroc ?",
          "Une place de marché a besoin de densité : tant que le catalogue est mince, les alertes « voiture proche » ne servent à rien et les garages ne voient pas de visites. "
          "Une ville nous permet aussi de rencontrer les garages en personne, avec un mois d'essai. Rabat, puis les autres villes, viennent après validation."),
       qa("Pourquoi cibler d'abord les particuliers alors que ce sont les garages qui paient ?",
          "Parce que les garages paient pour une audience qui n'existe pas encore. Les particuliers, attirés par l'estimation gratuite, créent les annonces ; "
          "les garages viennent ensuite chercher cette audience.")]
st.append(PageBreak())

# ───────── SLIDE 11 ─────────
st += [banner("SLIDE 11 · ≈ 1 MIN 10", "Positionnement face à la concurrence", GREEN), sp(6)]
st.append(P("CE QUE MONTRE LA SLIDE", sH))
st.append(table(["Fonctionnalité", "Avito", "Moteur.ma", "Wandaloo", "Taman Pro"], [
    ["Estimation du prix par IA", "—", "—", "Partiel", "Oui"],
    ["Conseils de prix au vendeur", "—", "—", "—", "Oui"],
    ["Alertes de recherche intelligentes", "—", "—", "—", "Oui"],
    ["Suivi des baisses de prix", "—", "—", "—", "Oui"],
    ["Badge professionnel vérifié", "—", "Partiel", "—", "Oui"],
    ["Badge « bonne affaire »", "—", "—", "—", "Prévu"],
    ["Assistant IA en darija", "—", "—", "—", "Prévu"],
    ["Détection de fraude", "—", "—", "—", "Prévu"],
], [6.2 * cm, 2.3 * cm, 2.6 * cm, 2.6 * cm, CW - 13.7 * cm]))
st.append(sp(4))
st.append(P("Encadré : « Estimer, surveiller, conseiller. Aucun acteur ne combine aujourd'hui IA, confiance et expérience mobile. » "
            "Source affichée : analyse des plateformes marocaines, plan directeur (2025).", sBody))
st.append(speech("CE QUE TU DIS", [
    "« Voici où nous nous situons face aux acteurs actuels : Avito, Moteur.ma et Wandaloo. Ces plateformes montrent des voitures. Aucune ne combine une estimation du prix par IA, des conseils au vendeur, "
    "des alertes intelligentes et le suivi des baisses de prix. Wandaloo n'offre qu'une cote partielle, et Moteur.ma un badge professionnel partiel.",
    "Notre promesse tient en trois verbes : <b>estimer, surveiller, conseiller</b>. Taman Pro aide à décider, pas seulement à chercher.",
    "Soyons clairs sur l'état d'avancement : les <b>cinq premières lignes sont déjà disponibles</b> dans le prototype en ligne. Les trois dernières, le badge « bonne affaire », "
    "l'assistant en darija et la détection de fraude, sont <b>prévues</b> dans notre feuille de route. »"]))
st.append(sp(5))
st.append(keep([
    "<b>5 « Oui »</b> = livrés dans le prototype ; <b>3 « Prévu »</b> = feuille de route. Ne le laisse pas deviner au jury.",
    "Notre différenciation : l'<b>aide à la décision</b> (prix de référence, alertes, conseils), pas le volume d'annonces, où Avito gagne.",
    "Précision du modèle à citer si on te la demande : <b>8,1 % d'erreur médiane</b> sur 2 319 voitures jamais vues (prix demandés, pas prix de vente).",
    "La table date de <b>2025</b> : « à notre dernière analyse » est plus sûr que « aucun concurrent ne fait ça »."]))
st.append(P("QUESTIONS PROBABLES", sH))
st += [qa("Moteur.ma propose déjà une cote. Pourquoi dire « — » pour l'estimation ?",
          "Moteur.ma a un outil de cote séparé de la recherche : c'est une page à part, pas un verdict affiché sur chaque annonce, et elle n'est pas fondée sur un modèle entraîné sur les annonces de particuliers. "
          "Chez nous, l'estimation est dans le dépôt d'annonce et dans la recherche. Si vous avez un exemple contraire, nous le prenons volontiers : notre table est datée de 2025."),
       qa("Avito peut ajouter une estimation en quelques mois. Qu'est-ce qui vous protège ?",
          "Rien ne nous protège à lui seul si nous sommes passifs. Notre avance est une base de données marocaine propre, nettoyée, avec un modèle qui mesure honnêtement son erreur (8,1 %), "
          "la confiance construite avec les garages de Casablanca, et un produit pensé pour décider. Avito est un site généraliste : ce n'est pas sa priorité."),
       qa("Pourquoi vous comparer seulement à trois sites ?",
          "Ce sont les trois acteurs spécialisés ou généralistes les plus visibles sur notre jeu de données. Nous avons aussi analysé Kifal Auto, qui vend des voitures inspectées avec garantie, "
          "et les groupes Facebook et WhatsApp, qui représentent le gros volume informel : on y trouve de la darija, mais aucun repère de prix ni aucune sécurité.")]
st.append(PageBreak())

# ───────── SLIDE 14 ─────────
st += [banner("SLIDE 14 · ≈ 1 MIN 10", "Plan de lancement : objectifs à 3 mois", GREEN), sp(6)]
st.append(P("CE QUE MONTRE LA SLIDE", sH))
st.append(table(["Étape", "Actions"], [
    ["Pré-lancement (4 semaines)", "Tests utilisateurs, premières annonces (équipe + entourage, pour que le site ne soit pas vide), liste de garages à démarcher"],
    ["Mois 1 — Acquisition", "Estimation gratuite partagée : WhatsApp, Facebook, campus, LinkedIn"],
    ["Mois 2 — Garages", "Démarchage en personne avec 1 mois d'essai Pro Essentiel"],
    ["Mois 3 — Conversion", "Passage à l'offre payante, Boosts, bilan des indicateurs"],
], [4.6 * cm, CW - 4.6 * cm]))
st.append(sp(3))
st.append(P("Objectifs à 3 mois : <b>1 000</b> estimations · <b>200</b> membres inscrits · <b>300</b> annonces en ligne · <b>5</b> Pros payants. "
            "Ils sont suivis en direct dans l'espace administrateur du prototype.", sBody))
st.append(speech("CE QUE TU DIS", [
    "« Comment lançons-nous ? Nous visons, à trois mois, <b>1 000 estimations réalisées, 200 membres inscrits, 300 annonces en ligne et 5 professionnels payants</b>. Quatre étapes.",
    "D'abord un <b>pré-lancement de quatre semaines</b> : tests utilisateurs, premières annonces publiées avec notre entourage pour que le site ne soit pas vide, et la liste des garages à démarcher. "
    "Au <b>mois 1</b>, l'acquisition : l'estimation gratuite partagée sur WhatsApp, Facebook, sur le campus et sur LinkedIn, là où se fait aujourd'hui le marché informel. "
    "Au <b>mois 2</b>, les garages : démarchage en personne, avec un mois d'essai gratuit de Pro Essentiel. Au <b>mois 3</b>, la conversion : passage à l'offre payante, Boosts, et bilan des indicateurs.",
    "La logique est simple : les particuliers créent l'offre d'abord ; les garages paient ensuite pour l'audience que cette offre a créée. Ces indicateurs sont déjà suivis dans notre espace administrateur. »"]))
st.append(sp(5))
st.append(keep([
    "Entonnoir : 1 000 estimations → 200 inscrits (≈ 20 %) → 300 annonces. Plus d'annonces que de membres : un particulier peut publier <b>3 annonces</b>, un garage Pro Essentiel <b>15</b>.",
    "Les <b>5 Pros</b> viennent de l'essai gratuit du mois 2. Le document GTM suppose <b>10 garages en essai, dont 50 % convertis</b> : c'est une hypothèse à tester, pas un taux observé.",
    "5 × 990 = 4 950 MAD/mois : le mois 3 <b>n'est pas</b> le point de rentabilité. Ne l'affirme pas.",
    "Le « mois 1 » du plan correspond à <b>janvier 2027</b> (slide 15). Le pré-lancement se fait donc maintenant.",
    "Le mois 3 est un bilan : on ajuste les prix selon les chiffres réels."]))
st.append(P("QUESTIONS PROBABLES", sH))
st += [qa("Qu'est-ce qui vous dit que 1 000 personnes feront une estimation ?",
          "Rien ne le garantit : c'est un objectif. Il s'appuie sur la demande observée sur le marché : un véhicule publié génère en moyenne 60 intentions d'achat selon l'étude Avito, "
          "et chacun peut partager son résultat d'estimation sur WhatsApp. Nous mesurerons dès la première semaine et nous corrigerons le plan si le rythme est insuffisant."),
       qa("Comment obtenez-vous les premières annonces ? Un catalogue vide, ça ne fonctionne pas.",
          "C'est le problème de l'œuf et de la poule. Notre réponse : pendant le pré-lancement, l'équipe et son entourage publient les premières annonces. "
          "Ensuite, l'estimation gratuite sans compte attire les vendeurs, et les alertes « voiture proche » servent même quand le catalogue est encore petit."),
       qa("Pourquoi un garage paierait-il 990 MAD par mois ?",
          "Parce qu'une seule vente en plus couvre l'abonnement : le rapport note que ce montant reste inférieur à la marge d'une voiture. Le garage reçoit un badge vérifié, des statistiques de vues, "
          "des annonces en vedette, et il teste un mois gratuitement avant de payer. L'hypothèse de marge doit encore être vérifiée en entretien avec des garages."),
       qa("Avez-vous déjà parlé à des garages ou à des utilisateurs ?",
          "Pas encore : aucun entretien ni sondage n'a été mené à ce jour. C'est la première étape du pré-lancement. Ce que nous avons, c'est un prototype fonctionnel, "
          "un modèle mesuré sur des voitures jamais vues et des données de marché. Les preuves d'intérêt viendront du pilote."),
       qa("Comment suivez-vous les objectifs ?",
          "Les quatre indicateurs sont suivis en direct dans l'espace administrateur du prototype, face aux objectifs du mois 3. Nous les relisons chaque semaine et nous décidons de la suite à partir de ces chiffres.")]
st.append(PageBreak())

# ───────── FICHE SLIDES 12 13 15 ─────────
st += [banner("FICHES RAPIDES", "Slides voisines : ce que le jury peut te demander", NAVY), sp(6)]
st.append(P("SLIDE 12 — MODÈLE ÉCONOMIQUE (FREEMIUM)", sH))
st.append(table(["Offre", "Prix", "Contenu"], [
    ["Particulier", "Gratuit", "3 annonces, estimation IA, alertes"],
    ["Pro Essentiel", "990 MAD/mois", "15 annonces, badge vérifié, statistiques, 1 mois d'essai"],
    ["Pro Plus", "1 990 MAD/mois", "Annonces illimitées, 5 en vedette, rapport de prix du stock"],
    ["Boost", "49 MAD / 7 jours", "En tête des résultats, badge « En vedette »"],
], [3.2 * cm, 3.6 * cm, CW - 6.8 * cm]))
st.append(P("• <b>Justification</b> : fourchette de 1 000 à 2 000 MAD/mois du plan directeur pour un outil pro ; Boost = achat d'impulsion (49 MAD ≈ 0,03 % d'une voiture à 150 000 MAD).", sBul))
st.append(P("• <b>44 600 MAD/mois</b> est un scénario illustratif (30 Pros + 100 Boosts). Le document GTM situe 35 Pros vers le mois 9 et 50 au mois 12 ; au mois 3, l'objectif est 5.", sBul))
st.append(P("• <b>Paiement</b> : virement, CashPlus, Wafacash, espèces, validé par un administrateur ; paiement en ligne (CMI) prévu.", sBul))
st.append(P("SLIDE 13 — IDENTITÉ", sH))
st.append(P("• « Taman » = le prix en darija ; « Pro » = sérieux. Bleu nuit #0B2028, vert menthe #A6EEE3, Space Grotesk. "
            "Accroche : « L'instinct de conduire. Le pouvoir de choisir. » Ton : vouvoiement, clair, direct.", sBul))
st.append(P("SLIDE 15 — FEUILLE DE ROUTE À 12 MOIS (M1 = JANVIER 2027)", sH))
st.append(P("• Lancement public et tests → badge de prix et vérifications → paiement en ligne → assistant IA (français, puis darija) → score vendeur et détection d'anomalies → "
            "recommandations et application mobile → partenariats B2B (banques, assureurs). Chaque étape démarre si l'objectif de la précédente est atteint (document GTM).", sBul))
st.append(sp(4))
st.append(P("QUESTIONS TRANSVERSALES", sH))
st += [qa("Vous collectez des annonces sur Avito et d'autres sites. Est-ce légal ?",
          "C'est une limite que nous assumons : la conformité aux conditions d'utilisation de ces sites et à la loi 09-08 (CNDP) est à traiter avant l'ouverture au public. "
          "Le plan est de remplacer ces données par nos propres annonces et par des partenariats, avant le lancement commercial."),
       qa("Vous annoncez « zéro budget ». Est-ce réaliste en exploitation ?",
          "Le prototype ne coûte rien, grâce aux offres gratuites. Mais l'hébergement gratuit de Vercel est réservé à un usage non commercial : en exploitation il faudra des offres payantes "
          "(environ 20 USD par mois pour Vercel Pro, puis un cluster Atlas dédié). Le document de prévision retient environ 6 000 MAD par mois au lancement, marketing compris."),
       qa("Quelle est la précision de votre estimation et quelles sont ses limites ?",
          "8,1 % d'erreur médiane et 82,8 % des estimations à moins de 20 % du prix réel, sur 2 319 voitures jamais vues. Limites : ce sont des prix demandés, pas des prix de vente, "
          "et l'erreur monte à environ 22 % au-delà de 500 000 MAD. La fiabilité affichée (haute, moyenne, faible) correspond à la précision réelle."),
       qa("Quel est votre principal risque go-to-market ?",
          "La conversion des garages : tout notre chiffre d'affaires en dépend. C'est pourquoi nous testons avec un essai gratuit d'un mois, nous suivons le taux de passage à l'offre payante "
          "et nous ajusterons offre et prix au bilan du mois 3.")]

doc.build(st, onFirstPage=footer, onLaterPages=footer)
print("OK", OUT)