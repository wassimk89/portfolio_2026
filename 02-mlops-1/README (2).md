# 02 – TP1 MLOps : benchmark ResNet18, MobileNetV2 et EfficientNetB0 sur CIFAR-10

## Objectif

Comparer trois architectures de classification d'images dans un protocole d'entraînement strictement identique, avec **ClearML** pour tracer chaque expérience (métriques, courbes, paramètres).

- **ResNet18** : référence équilibrée.
- **MobileNetV2** : modèle léger destiné à l'embarqué.
- **EfficientNetB0** : architecture récente conçue pour être efficace en nombre de paramètres.

## Technologies

- Python, PyTorch / torchvision (modèles instanciés avec `weights=None`)
- ClearML (suivi des expériences, projet `TP1-Benchmark-MLOps-0`)
- Jeu de données : CIFAR-10
- GPU pour l'entraînement et la mesure de latence

## Protocole expérimental (identique pour les 3 modèles)

| Élément | Valeur |
|---|---|
| Initialisation | Entraînement de zéro (`weights=None`) |
| Seed | 42 |
| Époques | 10 |
| Optimiseur | Adam (lr = 1e-3, weight_decay = 1e-4) |
| Batch | 128 |
| Augmentation | Flip horizontal + random crop |
| Normalisation | Identique pour tous |
| Précision / rappel | Macro-moyennes sur le jeu de test, à l'époque 10 |
| Latence | Batch 1 sur GPU, 20 itérations de warm-up puis 100 mesures |

## Architecture du travail

**Partie 1 (notebook `TP1_MLOPS_partie1.ipynb`)** : pipeline MLOps niveau 0 sur ResNet18, exécuté sur Google Colab.

1. Installation des dépendances et connexion à ClearML (`clearml-init`).
2. Extraction et analyse de CIFAR-10 (distribution des classes, échantillons d'images), tracées dans ClearML (projet `TP1-MLOps-0-Vision`, tâche `Task_ALL_In_One`).
3. Préparation des données : hyperparamètres connectés à ClearML (`task.connect`), augmentation (flip horizontal, random crop), normalisation, DataLoader.
4. Entraînement de ResNet18 sur 5 époques, avec loss et accuracy envoyées à ClearML à chaque époque et un checkpoint sauvegardé et téléversé à chaque époque.
5. Évaluation : matrice de confusion enregistrée dans ClearML.
6. Model Registry : upload du checkpoint comme artefact puis publication avec `OutputModel`.
7. Serving : rechargement du checkpoint et démonstration avec une interface Gradio.

**Partie 2 (benchmark)** : même protocole appliqué à ResNet18, MobileNetV2 et EfficientNetB0 (10 époques), une tâche ClearML par modèle dans le projet `TP1-Benchmark-MLOps-0` (`TP1-Benchmark-ResNet18`, `TP1-Benchmark-MobileNetV2`, `TP1-Benchmark-EfficientNetB0`). Après l'entraînement : mesure du nombre de paramètres, du poids du modèle et de la latence. Le rapport PDF documente cette partie.

## Comment lancer

Le notebook a été exécuté sur Google Colab (GPU recommandé).

1. Ouvrir `TP1_MLOPS_partie1.ipynb` dans Colab.
2. Exécuter la cellule d'installation :
   ```bash
   pip install clearml torch torchvision matplotlib scikit-learn gradio --upgrade
   ```
3. Exécuter `clearml-init` et coller **ses propres** identifiants, créés sur https://app.clear.ml/settings/workspace-configuration.
4. Exécuter les cellules dans l'ordre. CIFAR-10 est téléchargé automatiquement par torchvision.

Les identifiants ClearML ont été retirés des sorties du notebook publié ici. Les poids des modèles (`.pt`) ne sont pas versionnés dans ce dépôt.

## Résultats (époque 10)

| Modèle | Précision (%) | Rappel (%) | Paramètres | Poids (MB) | Inférence (ms/image) |
|---|---|---|---|---|---|
| ResNet18 | 77,56 | 76,25 | 11 181 642 | 44,81 | 2,68 |
| MobileNetV2 | 64,49 | 62,08 | 2 236 682 | 9,19 | 7,83 |
| EfficientNetB0 | 28,45 | 27,65 | 4 020 358 | 16,38 | 10,14 |

## Analyse

- **ResNet18** est le meilleur sur toutes les métriques et converge proprement : les courbes d'entraînement et de validation restent proches, sans sur-apprentissage.
- **MobileNetV2** a environ 5 fois moins de paramètres que ResNet18 mais il est moins précis, et plus lent en batch 1 sur GPU. Cause : les convolutions séparables en profondeur réduisent le nombre d'opérations, mais enchaînent beaucoup de petites couches, peu efficaces sur GPU. Sur CPU ou sur un appareil embarqué, le classement pourrait s'inverser.
- **EfficientNetB0** est instable : après un pic vers l'époque 5-6, sa loss d'entraînement remonte. Ce n'est donc pas du sur-apprentissage. Hypothèse la plus plausible : un learning rate de 1e-3 trop élevé pour cette architecture. Le tableau donne les valeurs à l'époque 10 et non le meilleur point, ce qui pénalise probablement ce modèle.

## Conclusion

Le rapport retient MobileNetV2 pour son rapport poids / performance / coût. Avec un learning rate réduit et un scheduler, EfficientNetB0 pourrait être réévalué.

## Fichiers

- `TP1_MLOPS_partie1.ipynb` : notebook de la partie 1 (pipeline ResNet18 avec ClearML), exécuté, identifiants retirés.
- `TP1_MLOps_KSYAR_WASSIM.pdf` : rapport complet avec les courbes ClearML et les liens vers les trois expériences.
