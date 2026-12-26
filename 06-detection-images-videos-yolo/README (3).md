# 06 – Détection d'objets dans des images et des vidéos avec YOLO26 (TP2)

## Objectif

Utiliser YOLO26 pour la détection d'objets sur des images, des vidéos et un flux webcam, avec des interfaces Gradio, puis fine-tuner le modèle sur un jeu de données de sécurité sur chantier (détection d'équipements de protection individuelle).

## Technologies

Python 3.13, Ultralytics 8.4.182 (YOLO26), PyTorch 2.11 (CUDA), OpenCV, Gradio, ffmpeg, pandas, matplotlib. Exécution sur Google Colab avec un GPU Tesla T4.

## Contenu du notebook

**Partie 1 – Détection sur une image.** Chargement du modèle pré-entraîné `yolo26n.pt` (80 classes COCO), fonction de détection et interface Gradio avec curseur de confiance.
Exercice 1 : comparaison des seuils 0,20 / 0,50 / 0,80 sur `bus.jpg`.

**Partie 2 – Détection sur vidéo.**
- Traitement d'une vidéo enregistrée image par image : écriture en AVI (MJPG) puis conversion en MP4 H.264 avec ffmpeg, pour une lecture dans le navigateur.
- Test sans interface sur un clip de démonstration de 60 images à 20 images/s, généré en faisant défiler `bus.jpg`.
- Interface Gradio pour vidéo, puis webcam en quasi temps réel (flux Gradio, une image toutes les 0,1 s).
- Exercice 2 : mesure de la latence d'inférence selon la taille d'image.

**Partie 3 – Fine-tuning sur Atharion PPE v1.0 (sous-ensemble public).** 3 classes : `Person`, `Hardhat`, `Safety Vest`. Transfer learning à partir de `yolo26n.pt` : 10 époques, `imgsz=640`, `batch=8`. Évaluation sur le jeu de validation, test sur des images du dossier Test, interface Gradio du modèle fine-tuné.
Exercice 3 : analyse sur 5 images de test (comparaison des comptages prédits et réels).

## Comment lancer

1. Ouvrir le notebook dans Google Colab, GPU T4.
2. Exécuter les cellules dans l'ordre.
3. Pour la partie 3, téléverser `atharion-v1.0-public.zip` quand la cellule le demande, et le décompresser dans `/content` (`!unzip -q atharion-v1.0-public.zip -d /content`) pour que les chemins `/content/atharion-v1.0-public/...` des cellules suivantes soient corrects.

Le jeu de données (archive d'environ 94 Mo, sources aux licences variées, voir son fichier `NOTICE.md`) n'est pas inclus dans ce dépôt.

## Résultats

**Exercice 1 : seuil de confiance sur `bus.jpg`**

| Seuil | Objets détectés | Confiance moyenne (%) | Confiance minimale (%) | Classes |
|---|---|---|---|---|
| 0,20 | 5 | 82,3 | 65,6 | 4 `person`, 1 `bus` |
| 0,50 | 5 | 82,3 | 65,6 | 4 `person`, 1 `bus` |
| 0,80 | 4 | 86,5 | 84,6 | 3 `person`, 1 `bus` |

**Exercice 2 : latence d'inférence par image (`yolo26n`, T4)**

| imgsz | Latence (ms) | Images/s maximum |
|---|---|---|
| 320 | 15,8 | 63,1 |
| 640 | 17,7 | 56,4 |
| 960 | 18,7 | 53,4 |

Le flux Gradio est limité à 10 images/s (`stream_every=0.1`), auxquelles s'ajoute le transfert réseau navigateur ↔ Colab.

**Partie 3 : validation du fine-tuning** (`yolo26n`, 2 390 221 paramètres, 5,4 GFLOPs, 170 images de validation, 994 instances)

| Classe | Précision | Rappel | mAP50 | mAP50-95 |
|---|---|---|---|---|
| Toutes | 0,877 | 0,754 | 0,855 | 0,477 |
| Person | 0,884 | 0,802 | 0,867 | 0,498 |
| Hardhat | 0,926 | 0,722 | 0,876 | 0,446 |
| Safety Vest | 0,821 | 0,739 | 0,823 | 0,486 |

Vitesse sur T4 : 5,8 ms d'inférence par image.

**Exercice 3 :** sur 5 images de test (`conf=0.4`), le nombre de personnes, de casques et de gilets prédits est égal au nombre annoté (5 / 5 / 5). Cette comparaison par comptage ne vérifie pas la position des boîtes.

## Limites

- Le clip vidéo de test est généré à partir d'une image fixe, ce n'est pas une scène en mouvement.
- Les métriques sont calculées sur le jeu de validation, qui sert aussi à choisir `best.pt` ; le jeu de test n'a pas de métrique.
- Modèle Nano, 10 époques seulement, sous-ensemble public du jeu de données.

## Fichiers

- Notebook du TP, avec ses sorties.
