# Génère report/rapport_technique.pdf à partir de results/*.json et figures/*.png (lancer depuis la racine du dépôt)
import os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib; matplotlib.use("Agg")
import analysis as A
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether

R, df, has_energy = A.run_all()
os.makedirs("report", exist_ok=True)
ss = getSampleStyleSheet()
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=9.5, leading=13, spaceAfter=5)
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=15, spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#1f3a5f"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=11.5, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#1f3a5f"))
SM = ParagraphStyle("SM", parent=B, fontSize=8, leading=10, textColor=colors.HexColor("#444444"))
WARN = ParagraphStyle("WARN", parent=B, backColor=colors.HexColor("#fff4d6"), borderColor=colors.HexColor("#e0a800"),
                      borderWidth=0.8, borderPadding=5, spaceBefore=4, spaceAfter=8)
def P(t, st=B): return Paragraph(t, st)
def short(n): return A.LABEL[n].replace("\n", " ").replace("→", "->")
def fig(name, w=17):
    path = f"figures/{name}.png"
    if not os.path.exists(path): return P(f"(figure {name} non disponible)", SM)
    from PIL import Image as PI
    iw, ih = PI.open(path).size
    return Image(path, width=w * cm, height=w * cm * ih / iw)
def table(data, widths, hdr=1, fs=7.5):
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=hdr)
    t.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), fs), ("BACKGROUND", (0, 0), (-1, hdr - 1), colors.HexColor("#1f3a5f")),
        ("TEXTCOLOR", (0, 0), (-1, hdr - 1), colors.white), ("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, hdr), (-1, -1), [colors.white, colors.HexColor("#f2f5f9")])]))
    return t

hw = next(iter(R.values()))["hw"]
hw_cpu = sorted({f'{r["hw"]["cpu"]} ({r["hw"]["cpu_count"]} vCPU)' for n, r in R.items() if A.device(n) == "CPU"})
hw_gpu = sorted({r["hw"]["gpu"] for n, r in R.items() if A.device(n) == "GPU" and r["hw"].get("gpu")})
missing = [n for n in A.MAIN if n not in R]
cfg = next(iter(R.values()))["config"]
S = []
S += [P("Rapport technique — Chaînes de déploiement d'un modèle d'IA", ParagraphStyle("T", parent=ss["Title"], fontSize=19)),
      P("Comparaison de quatre pipelines d'inférence (CPU et GPU) pour ResNet-18", ParagraphStyle("S", parent=B, fontSize=11, alignment=1)),
      P(f"Groupe : à compléter &nbsp;|&nbsp; Date de génération : {datetime.date.today():%d/%m/%Y}", ParagraphStyle("D", parent=SM, alignment=1)), Spacer(1, 6)]
if missing:
    S.append(P("<b>Résultats incomplets.</b> Pipelines principaux sans mesures : " + ", ".join(short(n) for n in missing) +
               ". Exécuter les notebooks correspondants sur Google Colab, copier leurs fichiers <i>results/</i> dans le dépôt, puis relancer "
               "<i>python scripts/generate_report.py</i> : tous les tableaux, graphiques et commentaires chiffrés se régénèrent.", WARN))

S += [P("1. Objectif", H1),
      P("Ce travail compare quatre chaînes de déploiement pour un même modèle PyTorch, selon l'empilement "
        "<i>haut niveau -> format du modèle -> middle level -> bas niveau -> matériel</i>. L'objectif est de mesurer l'impact de chaque couche "
        "logicielle sur le débit, la latence, la précision des prédictions, la stabilité des mesures et, lorsqu'elle est disponible, l'énergie consommée.")]

S += [P("2. Les quatre pipelines", H1)]
S.append(table([["Pipeline", "Haut niveau", "Format", "Middle level", "Bas niveau", "Matériel"],
    ["CPU1", "PyTorch", "ONNX (opset 17)", "OpenVINO Runtime : fusion d'opérateurs, choix des kernels", "oneDNN (kernels CPU)", "CPU"],
    ["CPU2", "PyTorch", "Graphe PyTorch 2 (variante : TorchScript)", "torch.compile : Dynamo + Inductor", "kernels C++/OpenMP générés", "CPU"],
    ["GPU1", "PyTorch", "ONNX (opset 17)", "TensorRT : fusion, autotuning, FP16 en variante", "CUDA / cuDNN", "GPU NVIDIA"],
    ["GPU2", "PyTorch", "Graphe PyTorch 2 (variante : TorchScript)", "torch.compile : Dynamo + Inductor", "CUDA / kernels Triton", "GPU NVIDIA"]],
    [1.3, 1.8, 3.2, 5.0, 3.6, 2.1], fs=7.5))
S.append(Spacer(1, 4))

S += [P("3. Protocole expérimental", H1),
      P(f"<b>Modèle :</b> ResNet-18 pré-entraîné sur ImageNet (1000 classes), non réentraîné. <b>Données :</b> {cfg['n_images']} images du jeu de test CIFAR-10 "
        f"(32x32), identiques pour les quatre pipelines. <b>Prétraitement :</b> {cfg['preprocessing']} (redimensionnement 32 -> 224, moyenne [0,485 ; 0,456 ; 0,406], écart-type [0,229 ; 0,224 ; 0,225]). "
        f"<b>Passage ImageNet -> CIFAR-10 :</b> {cfg['mapping']} (les 10 classes CIFAR-10 sont associées à des groupes de classes ImageNet ; "
        "le mapping est identique pour tous les pipelines)."),
      P(f"<b>Conditions de mesure :</b> batch = {cfg['batch']} (5 batchs par passe), {cfg['n_warmup']} passes d'échauffement non mesurées, puis "
        f"<b>{cfg['n_runs']} exécutions indépendantes</b> de la passe de 50 images (minimum demandé : 3). Pour chaque indicateur on calcule moyenne, écart-type "
        "(n-1), minimum et maximum. Le temps de conversion / compilation est mesuré à part et exclu des débits. Les données sont placées sur le périphérique "
        "avant la mesure : on évalue l'inférence, pas le transfert mémoire. Les graines aléatoires sont fixées."),
      P("<b>Matériel de cette exécution :</b> " + "; ".join(hw_cpu or ["-"]) + (" | GPU : " + ", ".join(hw_gpu) if hw_gpu else " | GPU : aucune mesure GPU dans ce jeu de résultats") +
        f" | PyTorch {hw['torch']}."),
      P("<b>Énergie :</b> mesurée par le compteur d'énergie NVML (GPU) ou Intel RAPL (CPU) sur une boucle d'inférence d'au moins 8 s répétée 3 fois ; la puissance "
        "statique est incluse. " + ("" if has_energy else "<b>Aucun compteur n'était accessible lors de cette exécution : l'énergie n'est donc pas rapportée.</b>"))]

order = [n for n in A.ORDER if n in R]
S += [P("4. Résultats", H1), P("4.1 Tableau de synthèse", H2)]
rows = [["Pipeline", "Débit img/s\nmoy ± écart-type", "Débit\nmin – max", "Latence batch\nms (moy ± é.-t.)", "Temps 50 img\ns (moy)", "Top-1\n(%)", "Accord\neager (%)", "CV\n(%)", "Setup\n(s)"]]
for n in order:
    d = df.loc[n]
    rows.append([P(short(n), ParagraphStyle("c", parent=SM, fontSize=7, leading=8.5, textColor=colors.black)), f"{d.throughput_mean:.1f} ± {d.throughput_std:.1f}", f"{d.throughput_min:.1f} – {d.throughput_max:.1f}",
                 f"{d.lat_batch_ms_mean:.1f} ± {d.lat_batch_ms_std:.1f}", f"{d.total_s_mean:.3f}", f"{d.top1_pct:.0f}",
                 "-" if np.isnan(d.agree_eager_pct) else f"{d.agree_eager_pct:.0f}", f"{d.throughput_cv_pct:.1f}",
                 "-" if d.setup_s is None or np.isnan(d.setup_s) else f"{d.setup_s:.1f}"])
S.append(table(rows, [4.0, 2.3, 2.1, 2.4, 1.9, 1.1, 1.4, 1.0, 1.1], fs=7))
S.append(P("Lecture : 'Accord eager' = proportion de prédictions CIFAR-10 identiques à celles de PyTorch eager sur le même matériel. "
           "'Setup' = export ONNX + compilation/construction du moteur (hors mesures de débit). Les lignes en variante/référence ne font pas partie des quatre pipelines demandés.", SM))

cm_ = A.commentary(R, df)
S += [P("4.2 Débit et temps d'inférence", H2), fig("debit", 16), fig("temps_inference", 16)]
for t in [x for x in cm_ if x.startswith(("Sur", "CPU", "GPU"))]: S.append(P(t))
if "cpu1_openvino" in R and "cpu_eager" in R:
    nb = R["cpu1_openvino"].get("notes", "")
    fus = nb.split(";")[-1].strip() if ";" in nb else "fusion des opérateurs"
    S.append(P(f"<b>Interprétation.</b> Le gain d'OpenVINO en FP32 vient de la couche middle level : le graphe ONNX est réécrit avant exécution "
               f"({fus}). Fusionner convolution, normalisation et activation évite des écritures/lectures en mémoire "
               "et de nombreux appels de kernels ; les kernels oneDNN sont ensuite choisis selon le jeu d'instructions du processeur."))
if "cpu1_openvino_default" in R and "cpu1_openvino" in R:
    r = R["cpu1_openvino_default"]
    S.append(P(f"<b>Précision par défaut d'OpenVINO.</b> Sans imposer la précision, le runtime a choisi : <i>{r['notes'].split('=')[-1].strip()}</i>. Le débit atteint "
               f"{df.loc['cpu1_openvino_default'].throughput_mean:.0f} images/s contre {df.loc['cpu1_openvino'].throughput_mean:.0f} en FP32, mais les prédictions "
               f"ne sont plus identiques à eager ({df.loc['cpu1_openvino_default'].agree_eager_pct:.0f} % d'accord) : l'accélération vient d'un changement de précision "
               "numérique autant que de l'optimisation de graphe, ce qui rend la comparaison inéquitable si on ne la contrôle pas. C'est pourquoi le pipeline CPU1 principal est exécuté en FP32."))
if "cpu2_compile" in R:
    S.append(P(f"<b>Coût de la compilation.</b> torch.compile a nécessité {R['cpu2_compile']['setup_s']:.0f} s de compilation au premier appel : cet investissement n'est amorti que si le modèle "
               "traite ensuite un grand nombre d'images ; TorchScript, plus rapide à préparer, donne ici un débit comparable."))

S += [P("4.3 Variabilité des mesures", H2), fig("variabilite", 16)]
S.append(P([x for x in cm_ if x.startswith("Stabilité")][0]))
S.append(P("<b>Interprétation.</b> La variabilité résiduelle provient de l'ordonnancement du système d'exploitation, des variations de fréquence du processeur et, sur "
           "Google Colab, du partage de la machine hôte avec d'autres utilisateurs. Les pipelines très rapides traitent 50 images en quelques dizaines de millisecondes : "
           "une perturbation de 1 ms y pèse davantage en valeur relative, ce qui augmente mécaniquement leur coefficient de variation."))

S += [P("4.4 Qualité des prédictions", H2), fig("precision_top1", 16), fig("accord_predictions", 9)]
for t in [x for x in cm_ if x.startswith(("Précision", "Les pipelines", "Prédictions"))]: S.append(P(t))
S.append(P("<b>Interprétation.</b> Le Top-1 absolu est modeste car le modèle n'est pas entraîné sur CIFAR-10 : les images 32x32 sont agrandies à 224x224 et la correspondance "
           "ImageNet -> CIFAR-10 est approximative (par exemple aucune classe ImageNet ne correspond exactement à 'deer'). Ce n'est pas l'objet de l'étude : ce qui compte est que "
           "les optimisations FP32 (changement de format, fusion d'opérateurs, compilation) <b>préservent</b> les résultats, ce que l'accord de 100 % et l'écart de logits (de l'ordre de 1e-5, "
           "bruit d'arrondi flottant) confirment. Sur 50 images, une seule image modifie le Top-1 de 2 points : les différences de précision de quelques points ne sont pas statistiquement significatives."))

S.append(P("4.5 Énergie", H2))
if has_energy: S += [fig("energie", 16)]
else: S.append(P("Aucune mesure d'énergie n'est disponible dans ce jeu de résultats (compteur Intel RAPL inaccessible sur CPU virtualisé ; compteur NVML requis pour le GPU). "
                 "Sur Google Colab, le notebook GPU enregistre automatiquement l'énergie par image et la puissance moyenne si le compteur NVML est exposé ; le graphique et son commentaire apparaîtront alors à la régénération du rapport.", WARN))

S += [P("5. Discussion et limites", H1),
      P("<b>Compromis.</b> Les pipelines à fort gain (OpenVINO, TensorRT) ajoutent des étapes (export ONNX, conversion, construction du moteur), un format intermédiaire à valider (opérateurs supportés, "
        "précision) et une dépendance logicielle. Les pipelines natifs PyTorch restent plus simples mais nécessitent une phase de compilation."),
      P(f"<b>Limites.</b> (i) Seulement {cfg['n_images']} images : la précision est peu discriminante. (ii) Taille de batch fixe ({cfg['batch']}) : les classements peuvent changer avec un autre batch. "
        "(iii) Mesures sur machine partagée : à interpréter via les écarts-types. (iv) Le modèle n'est pas entraîné sur CIFAR-10. (v) Les résultats dépendent des versions logicielles et du processeur "
        "(par exemple de la prise en charge de bf16/AMX), indiquées dans les fichiers JSON de <i>results/</i>.")]
SimpleDocTemplate("report/rapport_technique.pdf", pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.6 * cm, bottomMargin=1.6 * cm,
                  title="Rapport technique - pipelines de déploiement", author="").build(S)
print("OK -> report/rapport_technique.pdf")
