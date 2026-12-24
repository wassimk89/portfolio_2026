# 05 – Détection d'objets avec YOLOv8 (coco128)

## Objectif

Atelier de détection d'objets : entraîner `yolov8n` sur le jeu de données `coco128` (128 images, 80 classes), l'évaluer (précision, rappel, mAP), l'utiliser en inférence, l'exporter, puis explorer l'effet de la taille d'image, de la taille du modèle et du seuil de confiance.

## Technologies

Python, Ultralytics 8.4.216 (YOLOv8), PyTorch 2.14.1 (CUDA), OpenCV, Gradio, ONNX / onnxslim. Exécution sur Google Colab avec un GPU Tesla T4.

## Déroulement du notebook

| Étape | Contenu |
|---|---|
| 3.1 | Préparation de l'environnement (vérification du GPU, installation d'Ultralytics) |
| 3.2 – 3.4 | Entraînement de `yolov8n.pt` sur `coco128.yaml` : 20 époques, `imgsz=640`, `batch=16`, `patience=10` |
| 3.5 | Courbes d'entraînement, matrices de confusion, courbes PR et F1 |
| 3.6 | Validation du meilleur modèle (`best.pt`) : précision, rappel, mAP |
| 3.7 | Inférence sur 4 images de test (`conf=0.25`) |
| 3.9 | Démo Gradio (interface web avec curseur de confiance) |
| 3.10 | Export en ONNX (opset 12) et TorchScript |
| 3.11 | Sauvegarde du dossier d'entraînement sur Google Drive |
| Ex. 2 et 3 | Comparaison de la taille d'image (512, 640, 768) et du modèle (`yolov8n` contre `yolov8s`) |
| Ex. 4 | Seuil de confiance 0,25 contre 0,50 |
| Ex. 5 | Généralisation sur 3 images réelles (bus, chien, chevaux) |

## Comment lancer

1. Ouvrir le notebook dans Google Colab et choisir **Exécution → Modifier le type d'exécution → GPU (T4)**.
2. Exécuter les cellules dans l'ordre. `coco128` est téléchargé automatiquement par Ultralytics, ainsi que les images de test.
3. La cellule 3.11 monte Google Drive et demande une autorisation. Elle peut être ignorée si la sauvegarde n'est pas voulue.

## Résultats

**Validation du meilleur modèle** (`yolov8n`, 640 px, 20 époques) : 3 151 904 paramètres, 8,7 GFLOPs.

| Précision | Rappel | mAP50 | mAP50-95 |
|---|---|---|---|
| 0,750 | 0,696 | 0,781 | 0,586 |

**Exercices 2 et 3 : taille d'image et modèle** (20 époques chacun)

| Configuration | mAP50 | mAP50-95 | Entraînement (s) | Inférence (ms/image) | VRAM (Go) |
|---|---|---|---|---|---|
| n, 512 px | 0,747 | 0,574 | 60 | 3,16 | 1,50 |
| n, 640 px | 0,781 | 0,586 | 72 | 3,82 | 2,32 |
| n, 768 px | 0,785 | 0,596 | 85 | 4,79 | 3,22 |
| s, 640 px | 0,870 | 0,706 | 148 | 7,59 | 3,87 |

**Exercice 4 : seuil de confiance**

| Seuil | Précision | Rappel | mAP50 |
|---|---|---|---|
| 0,25 | 0,733 | 0,717 | 0,690 |
| 0,50 | 0,862 | 0,601 | 0,591 |

Un seuil plus élevé augmente la précision (moins de faux positifs) et diminue le rappel (plus d'objets ratés).

**Exercice 5 : généralisation (`conf=0.25`)**

| Image | Détections |
|---|---|
| `bus.jpg` | 4 `person`, 1 `bus`, 1 `skateboard`, 1 `stop sign` |
| `dog.jpg` | 1 `dog`, 1 `bicycle`, 1 `truck` |
| `horses.jpg` | 4 `horse` |

## Limites

- `coco128` sert à la fois à l'entraînement et à la validation : les métriques ci-dessus sont mesurées sur les images vues pendant l'entraînement. Elles ne mesurent pas la généralisation.
- `yolov8n.pt` est pré-entraîné sur COCO complet, qui contient ces 128 images.
- Seulement 20 époques et un modèle nano.

## Fichiers

- Notebook du TP (avec sorties).
- Rapport PDF.
- `best.pt` : meilleur modèle entraîné (environ 6,5 Mo).
