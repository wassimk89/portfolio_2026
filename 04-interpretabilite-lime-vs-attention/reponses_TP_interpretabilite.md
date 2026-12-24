# TP : Interprétabilité des LLM — LIME vs Attention (KV Cache)

Lien du notebook Colab (accès lecture) : *https://colab.research.google.com/drive/1QFVbemZPDYAhXsI1hEH7e8W92Img0tPb?usp=sharing*

## Réponses (Partie D)

**1. Résultats : les deux méthodes identifient-elles les mêmes mots ?**

Top-5 attention : est, Rabat, Casablanca, ou, Maroc. Top-5 LIME : est, Rabat, capitale, La, Casablanca. Trois mots sont communs aux deux méthodes : "est", "Rabat" et "Casablanca", c'est-à-dire les deux villes candidates et le verbe final. Parmi les mots attendus, l'attention retient "Rabat" et "Maroc" mais pas "capitale", alors que LIME retient "Rabat" et "capitale" mais pas "Maroc". La corrélation de Spearman entre les deux classements sur l'ensemble des mots est de -0,04, donc nulle : les méthodes concordent sur quelques mots mais leurs classements globaux sont sans rapport. Regarder un mot (attention) n'est pas la même chose que dépendre de ce mot (LIME).

**2. Rapidité et nombre d'appels.**

L'attention ne demande qu'une seule passe du modèle : les poids sont un sous-produit de la prédiction elle-même (39 ms). LIME demande 100 passes (une par prompt perturbé), soit 100 fois plus d'appels, pour 8,7 s, soit environ 223 fois plus de temps. Le rapport de temps dépasse celui des appels probablement parce que chaque appel de LIME ajoute un coût (tokenisation, textes de longueurs différentes, ajustement du modèle linéaire). Le coût de LIME croît avec num\_samples et la longueur du prompt ; celui de l'attention est négligeable une fois la prédiction faite.

**3. Limites.**

* **Attention brute** : elle montre où le modèle "regarde", pas ce qui cause la prédiction. Une attention élevée n'implique pas une influence forte sur la sortie ; une grande part de l'attention est souvent absorbée par le premier token ("attention sink"), peu informatif ; et on ne regarde ici que la dernière couche, moyennée sur les têtes, alors que l'information circule aussi par les couches précédentes, les connexions résiduelles et les MLP.
* **LIME** : résultat approximatif et instable (100 échantillons aléatoires seulement : une autre graine peut changer le classement, voir D.3) ; les prompts avec des mots supprimés sont des phrases agrammaticales, hors de la distribution d'entraînement du modèle ; le modèle local est linéaire et suppose les mots indépendants, alors que le sens dépend de leurs combinaisons ; le coût est élevé (une passe par échantillon).

