# Chaînes de déploiement d'un modèle d'IA — ResNet-18 sur CPU et GPU

## Objectif
Comparer quatre *deployment pipelines* d'un même modèle PyTorch (ResNet-18 pré-entraîné ImageNet, 50 images du jeu de test CIFAR-10) selon l'empilement
**haut niveau → format du modèle → middle level → bas niveau → matériel**, en mesurant débit, latence, précision Top-1, stabilité (10 exécutions : moyenne, écart-type, min, max) et énergie.

| Pipeline | Notebook | Chaîne |
|---|---|---|
| CPU1 | `notebooks/01_cpu1_pytorch_onnx_openvino.ipynb` | PyTorch → ONNX → OpenVINO Runtime → oneDNN → CPU |
| CPU2 | `notebooks/02_cpu2_pytorch_torchcompile.ipynb` | PyTorch → torch.compile (Inductor) / TorchScript → CPU |
| GPU1 | `notebooks/03_gpu1_pytorch_onnx_tensorrt.ipynb` | PyTorch → ONNX → TensorRT (FP32, FP16) → CUDA/cuDNN → GPU |
| GPU2 | `notebooks/04_gpu2_pytorch_torchcompile.ipynb` | PyTorch → torch.compile / TorchScript → CUDA → GPU |
| Analyse | `notebooks/05_analyse_comparaison.ipynb` | tableaux, graphiques, commentaires |

## Organisation du dépôt
```
notebooks/   4 notebooks de pipeline + 1 notebook d'analyse (Google Colab)
scripts/     analysis.py (graphiques) et generate_report.py (rapport PDF)
results/     mesures brutes (JSON + logits .npy) et summary.csv
figures/     graphiques générés
report/      rapport_technique.pdf
```

## Exécution (Google Colab)
1. **01 et 02** : *Exécution → Modifier le type d'exécution → CPU*. **03 et 04** : type d'exécution **GPU (T4)**.
2. Exécuter chaque notebook de haut en bas ; la dernière cellule télécharge `resultats_<pipeline>.zip`.
3. Décompresser les 4 zips dans `results/` du dépôt.
4. Générer figures et rapport en local : `pip install -r requirements.txt` puis `python scripts/generate_report.py`
   (ou exécuter le notebook 05 sur Colab).

Le code commun (données, prétraitement, modèle, protocole de mesure) est **identique dans les 4 notebooks** : mêmes 50 images, mêmes paramètres de prétraitement, batch = 10, 3 passes d'échauffement, 10 exécutions mesurées.

## Résultats actuellement dans `results/`
> ⚠️ Les mesures CPU ci-dessous proviennent d'un **environnement de validation** (1 vCPU Intel Xeon 2,1 GHz, sans GPU), **pas de Google Colab**. Les pipelines GPU1/GPU2 n'ont pas encore été exécutés.
> Remplacer `results/` par vos mesures Colab puis relancer `python scripts/generate_report.py` met à jour tableaux, graphiques, commentaires et rapport.

| Pipeline | Débit (img/s) | Latence (ms/img) | Top-1 | Accord eager | CV débit |
|---|---|---|---|---|---|
| PyTorch eager (référence) | 25.8 ± 1.0 | 38.86 ± 1.49 | 36 % | — | 3.7 % |
| **CPU1** ONNX → OpenVINO (FP32) | 40.4 ± 0.7 | 24.77 ± 0.42 | 36 % | 100 % | 1.7 % |
| CPU1 variante : OpenVINO, précision par défaut (bf16) | 227.9 ± 12.7 | 4.40 ± 0.28 | 38 % | 98 % | 5.6 % |
| CPU2 variante : TorchScript | 37.1 ± 1.6 | 27.00 ± 1.26 | 36 % | 100 % | 4.4 % |
| **CPU2** torch.compile (Inductor) | 34.9 ± 1.2 | 28.70 ± 1.03 | 36 % | 100 % | 3.6 % |

## Principales conclusions (environnement de validation, CPU)
- OpenVINO en FP32 reproduit exactement les prédictions de PyTorch (écart de logits de l'ordre de 1e-5) et accélère l'inférence grâce à la fusion d'opérateurs (305 → 112 nœuds).
- Laissé en précision par défaut, OpenVINO choisit bf16 sur ce processeur : bien plus rapide, mais quelques prédictions changent — la précision numérique doit être contrôlée pour comparer équitablement.
- torch.compile paie un coût de compilation au premier appel (≈ 40 s ici) pour un gain modeste sur ce modèle ; TorchScript donne un débit comparable avec une préparation bien plus courte.
- Conclusions GPU : à compléter après exécution des notebooks 03 et 04.

## Précisions méthodologiques
- Le modèle **n'est pas réentraîné** sur CIFAR-10 : les 1000 logits ImageNet sont réduits à 10 classes par maximum sur des groupes de classes (même mapping pour tous les pipelines). Le Top-1 absolu est donc modeste ; l'étude porte sur la **préservation** des prédictions.
- L'énergie est lue via NVML (GPU) ou Intel RAPL (CPU) et n'est rapportée que si le compteur est accessible.
