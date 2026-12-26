# 07 – Segmentation sémantique avec U-Net (Oxford-IIIT Pet)

## Objectif

Construire et entraîner un réseau **U-Net** pour segmenter des images pixel par pixel : chaque pixel d'une photo d'animal de compagnie reçoit une classe.

## Technologies

Python, TensorFlow / Keras, TensorFlow Datasets, NumPy, Matplotlib. Exécution sur Google Colab.

## Données

Jeu de données **Oxford-IIIT Pet** (`oxford_iiit_pet` dans TensorFlow Datasets) : 3 680 images d'entraînement et 3 669 images de test. Le jeu de test sert ici de jeu de validation.

Les masques contiennent les valeurs 1, 2 et 3. Elles sont ramenées à {0, 1, 2} en soustrayant 1, ce qui donne 3 classes (animal, arrière-plan, contour).

## Méthode

- **Prétraitement** : images redimensionnées à 128 × 128 et normalisées dans [0, 1]. Les masques sont redimensionnés avec l'interpolation `nearest`, pour ne pas créer de valeurs de classe intermédiaires. Batch de 16.
- **Architecture** : U-Net à 4 niveaux d'encodage (32, 64, 128, 256 filtres : 2 convolutions 3×3 puis max-pooling), un bottleneck à 512 filtres, un décodeur symétrique (convolution transposée, concaténation avec la couche d'encodage correspondante, 2 convolutions) et une sortie `Conv2D(3, 1, softmax)`. 4 skip connections. 7 760 163 paramètres entraînables.
- **Entraînement** : Adam, `sparse_categorical_crossentropy`, métrique accuracy.
- **Évaluation** : accuracy, loss de validation, Mean IoU (3 classes), comparaison visuelle image, masque réel et masque prédit.

## Comment lancer

1. Ouvrir le notebook dans Google Colab.
2. Exécuter les cellules dans l'ordre. Le jeu de données est téléchargé automatiquement par `tensorflow_datasets`.
3. Les deux cellules de la section « Exercice 1 » qui lisent `TP2_Image_segmentation.pdf` (l'énoncé du TP) ne sont pas nécessaires et peuvent être ignorées.

## Résultats

**Évolution de l'entraînement** (128 × 128, 15 époques, puis 10 époques supplémentaires)

| Époque | Accuracy train | Loss train | Accuracy validation | Loss validation |
|---|---|---|---|---|
| 5 | 0,836 | 0,424 | 0,839 | 0,420 |
| 15 | 0,902 | 0,252 | 0,873 | 0,355 |
| 25 | 0,922 | 0,195 | 0,872 | 0,428 |

- La validation s'améliore jusqu'à environ 15 époques, puis stagne : l'accuracy de validation reste autour de 0,87 et la loss de validation remonte (0,355 à 0,428) alors que celle d'entraînement continue de baisser. C'est le début du sur-apprentissage.
- **Mean IoU : 0,733**, calculé sur un lot de 16 images de validation.

**Exercice 5 : résolution 256 × 256** (batch de 8, 3 époques seulement)

| Résolution | Temps par époque | Accuracy validation | Loss validation |
|---|---|---|---|
| 128 × 128, époque 3 | environ 33 s | 0,809 | 0,492 |
| 256 × 256, époque 3 | environ 140 s | 0,724 | 0,680 |

Le temps par époque est multiplié par environ 4 (4 fois plus de pixels). Sur un entraînement aussi court, la résolution 256 n'est pas meilleure.

## Limites

- Le jeu de test sert de jeu de validation : il n'y a pas de jeu de test indépendant.
- Le Mean IoU est calculé sur un seul lot de 16 images, pas sur tout le jeu de validation.
- L'accuracy est dominée par l'arrière-plan ; le Mean IoU est plus informatif pour juger la qualité des contours.
- La comparaison 128 / 256 pixels porte sur 3 époques seulement.

## Fichiers

- Notebook du TP, avec ses sorties. Le modèle enregistré (`.keras`, environ 90 Mo avec l'état de l'optimiseur) n'est pas versionné.
