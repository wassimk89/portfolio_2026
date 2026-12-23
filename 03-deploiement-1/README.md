# Chaînes de déploiement d'un modèle d'IA — ResNet-18 sur CPU et GPU

## Objectif
Comparer quatre *deployment pipelines* d'un même modèle PyTorch (ResNet-18 pré-entraîné ImageNet, 50 images du jeu de test CIFAR-10) selon l'empilement
**haut niveau -> format du modèle -> middle level -> bas niveau -> matériel**, en mesurant débit, latence, précision Top-1, stabilité (10 exécutions : moyenne, écart-type, min, max) et énergie.

| Pipeline | Notebook | Chaîne |
|---|---|---|
| CPU1 | `notebooks/01_cpu1_pytorch_onnx_openvino.ipynb` | PyTorch -> ONNX -> OpenVINO Runtime -> oneDNN -> CPU |
| CPU2 | `notebooks/02_cpu2_pytorch_torchcompile.ipynb` | PyTorch -> torch.compile (Inductor) / TorchScript -> CPU |
| GPU1 | `notebooks/03_gpu1_pytorch_onnx_tensorrt.ipynb` | PyTorch -> ONNX -> TensorRT (FP32, FP16) -> CUDA/cuDNN -> GPU |
| GPU2 | `notebooks/04_gpu2_pytorch_torchcompile.ipynb` | PyTorch -> torch.compile / TorchScript -> CUDA -> GPU |
| Analyse | `notebooks/05_analyse_comparaison.ipynb` | tableaux, graphiques, commentaires |

## Organisation du dépôt
```
notebooks/   4 notebooks de pipeline (exécutés sur Google Colab) + 1 notebook d'analyse
scripts/     analysis.py (graphiques) et generate_report.py (rapport PDF et ce README)
results/     mesures brutes (JSON + logits .npy) et summary.csv
figures/     graphiques générés
report/      rapport_technique.pdf
```

## Exécution
1. Notebooks **01 et 02** : Google Colab, type d'exécution **Processeur**. Notebooks **03 et 04** : **GPU T4**. Exécuter chaque notebook de haut en bas ; la dernière cellule télécharge `resultats_<pipeline>.zip`.
2. Extraire les zips dans `results/`. Chaque notebook mesure sa propre référence PyTorch eager, car les machines Colab diffèrent d'une session à l'autre :
   les références des notebooks 02 et 04 sont conservées sous les noms `cpu_eager_nb02` et `gpu_eager_nb04`.
3. `pip install numpy pandas matplotlib pillow reportlab` puis `python scripts/generate_report.py` (régénère figures, rapport PDF et ce README).

Le code commun (données, prétraitement, modèle, protocole de mesure) est **identique dans les 4 notebooks** : mêmes 50 images, mêmes paramètres de prétraitement, batch = 10, 3 passes d'échauffement, 10 exécutions mesurées.

## Résultats (mesurés sur Google Colab)
Matériel : AMD EPYC 7B12 (2 vCPU); Intel(R) Xeon(R) CPU @ 2.20GHz (2 vCPU) | GPU : Tesla T4.

| Pipeline | Débit (img/s) | Latence (ms/img) | Top-1 | Accord eager | CV débit |
|---|---|---|---|---|---|
| PyTorch eager (session nb 01) | 10.9 ± 3.2 | 102.64 ± 42.59 | 64 % | - | 29.3 % |
| CPU1 ONNX->OpenVINO (FP32) | 15.4 ± 2.3 | 66.70 ± 12.01 | 64 % | 100 % | 15.3 % |
| CPU1 variante OpenVINO (précision défaut) | 14.9 ± 1.8 | 68.01 ± 8.66 | 64 % | 100 % | 12.3 % |
| PyTorch eager (session nb 02) | 19.9 ± 2.3 | 51.04 ± 7.20 | 64 % | - | 11.7 % |
| CPU2 variante TorchScript | 23.0 ± 2.5 | 44.06 ± 5.46 | 64 % | 100 % | 10.7 % |
| CPU2 torch.compile | 22.7 ± 2.2 | 44.54 ± 5.06 | 64 % | 100 % | 9.9 % |
| PyTorch eager (session nb 03) | 863.1 ± 103.2 | 1.17 ± 0.14 | 64 % | - | 12.0 % |
| GPU1 ONNX->TensorRT (FP32) | 1253.2 ± 14.0 | 0.80 ± 0.01 | 64 % | 100 % | 1.1 % |
| GPU1 variante TensorRT FP16 | 1208.7 ± 4.2 | 0.83 ± 0.00 | 64 % | 100 % | 0.3 % |
| PyTorch eager (session nb 04) | 945.5 ± 54.5 | 1.06 ± 0.06 | 64 % | - | 5.8 % |
| GPU2 variante TorchScript | 959.1 ± 10.3 | 1.04 ± 0.01 | 64 % | 100 % | 1.1 % |
| GPU2 torch.compile | 896.8 ± 6.6 | 1.12 ± 0.01 | 64 % | 100 % | 0.7 % |

## Principales conclusions
- CPU1 ONNX->OpenVINO (FP32) : 15.4 ± 2.3 images/s (66.70 ms/image), soit x1.41 par rapport à PyTorch eager mesuré dans la même session (10.9 images/s).
- CPU2 torch.compile : 22.7 ± 2.2 images/s (44.54 ms/image), soit x1.14 par rapport à PyTorch eager mesuré dans la même session (19.9 images/s).
- Sur CPU, le pipeline principal le plus rapide est CPU2 torch.compile.
- GPU1 ONNX->TensorRT (FP32) : 1253.2 ± 14.0 images/s (0.80 ms/image), soit x1.45 par rapport à PyTorch eager mesuré dans la même session (863.1 images/s).
- GPU2 torch.compile : 896.8 ± 6.6 images/s (1.12 ms/image), soit x0.95 par rapport à PyTorch eager mesuré dans la même session (945.5 images/s).
- Sur GPU, le pipeline principal le plus rapide est GPU1 ONNX->TensorRT (FP32).
- Sessions : le même PyTorch eager (CPU) mesuré dans 2 sessions Colab donne de 10.9 à 19.9 images/s (facteur 1.82). Les sessions ne sont pas directement comparables : chaque pipeline est comparé à la référence eager de sa propre session.
- Sessions : le même PyTorch eager (GPU) mesuré dans 2 sessions Colab donne de 863.1 à 945.5 images/s (facteur 1.10). Les sessions ne sont pas directement comparables : chaque pipeline est comparé à la référence eager de sa propre session.
- Stabilité : le coefficient de variation du débit va de 0.3 % (gpu1_tensorrt_fp16) à 29.3 % (cpu_eager). Les configurations au-dessus de 5 % (cpu_eager, cpu1_openvino, cpu1_openvino_default, cpu_eager_nb02, cpu2_torchscript, cpu2_compile, gpu_eager, gpu_eager_nb04) présentent une variabilité notable entre exécutions.
- Précision : Top-1 entre 64 % et 64 % sur 50 images (1 image = 2 points). Écart maximal des logits vs eager : 3.05e-05.
- Les pipelines FP32 reproduisent exactement les prédictions de PyTorch eager.

## Précisions méthodologiques
- Le modèle **n'est pas réentraîné** sur CIFAR-10 : les 1000 logits ImageNet sont réduits à 10 classes par maximum sur des groupes de classes (même mapping pour tous les pipelines). Le Top-1 absolu est donc modeste ; l'étude porte sur la **préservation** des prédictions.
- Énergie : voir `figures/energie.png`.
- Les mesures de débit varient d'une session Colab à l'autre : lire les facteurs d'accélération (pipeline / eager de la même session) plutôt que les valeurs absolues.
