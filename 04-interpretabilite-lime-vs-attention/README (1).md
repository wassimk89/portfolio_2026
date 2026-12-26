# 04 – Interprétabilité d'un LLM : LIME vs Attention (KV Cache)

## Objectif

Comparer deux façons d'expliquer la prédiction d'un petit modèle de langage :

- **Explication interne (boîte blanche)** : les poids d'attention, obtenus gratuitement pendant l'inférence grâce au KV Cache.
- **Explication externe (boîte noire)** : LIME, qui masque des mots du prompt au hasard et mesure l'effet sur la probabilité de la réponse.

**Modèle** : `Qwen/Qwen2.5-0.5B`
**Prompt** : « Quelle est la capitale du Maroc ? Est-ce Rabat ou Casablanca ? La capitale est »
**Token cible** : le premier token de `" Rabat"`.

## Technologies

Python, PyTorch, Transformers (Hugging Face), LIME (`lime`), NumPy, Matplotlib. Exécution sur Google Colab (GPU T4 conseillé, le CPU fonctionne mais LIME est plus lent).

## Méthode (notebook en 4 parties)

**A. Prédiction et observation des tenseurs.** Chargement du modèle avec `attn_implementation="eager"`, obligatoire pour récupérer les scores d'attention. Tokenisation du prompt, puis inférence avec `output_attentions=True` et `use_cache=True`. Formes observées : attentions = (batch, têtes, tokens requête, tokens clé) ; KV Cache = (batch, têtes KV, tokens, dimension de tête).

**B. Attention (boîte blanche).** Dernière couche, dernier token du prompt (`" est"`) comme requête, moyenne sur les têtes.

**C. LIME (boîte noire).** `LimeTextExplainer` avec `split_expression=r"\W+"`, `bow=False`, `mask_string=""` (les mots sont supprimés au lieu d'être remplacés par le jeton par défaut `UNKWORDZ`, qui injecterait des tokens parasites), `num_samples=100`, `num_features=20`, `random_state=0`. La fonction de prédiction renvoie `[1 - p, p]` avec `p = P(token cible | prompt perturbé)`.

**D. Comparaison.** Les scores d'attention des tokens d'un même mot sont additionnés pour comparer mot par mot avec LIME. Mesures : top-5 de chaque méthode, corrélation de Spearman, temps et nombre d'appels au modèle, stabilité de LIME avec une autre graine (`random_state=1`).

## Comment lancer

1. Ouvrir `TP_Interpretabilite_LIME_vs_Attention_1.ipynb` dans Google Colab, type d'exécution GPU T4.
2. Exécuter les cellules **dans l'ordre**. La première installe `lime` ; le modèle est téléchargé automatiquement depuis Hugging Face.

## Résultats (exécution Colab, détaillés dans `reponses_TP_interpretabilite.md`)

| Mesure | Attention | LIME |
|---|---|---|
| Top-5 des mots | est, Rabat, Casablanca, ou, Maroc | est, Rabat, capitale, La, Casablanca |
| Appels au modèle | 1 passe | 100 passes |
| Temps | 39 ms | 8,7 s (environ 223 fois plus) |

- Trois mots sont communs aux deux top-5 : « est », « Rabat » et « Casablanca ».
- La corrélation de Spearman entre les deux classements sur l'ensemble des mots est de **-0,04** : les méthodes concordent sur quelques mots mais leurs classements globaux sont sans rapport.
- Regarder un mot (attention) n'est pas la même chose que dépendre de ce mot (LIME).

## Limites

- **Attention brute** : elle montre où le modèle « regarde », pas ce qui cause la prédiction. Une grande part de l'attention est souvent absorbée par le premier token (« attention sink »). Ici, seule la dernière couche est utilisée, moyennée sur les têtes, alors que l'information circule aussi par les couches précédentes, les connexions résiduelles et les MLP.
- **LIME** : résultat approximatif et instable (100 échantillons aléatoires seulement). Les prompts avec des mots supprimés sont agrammaticaux, donc hors de la distribution d'entraînement du modèle. Le modèle local est linéaire et suppose les mots indépendants. Le coût est élevé : une passe par échantillon.

## Fichiers

- `TP_Interpretabilite_LIME_vs_Attention_1.ipynb` : notebook du TP.
- `reponses_TP_interpretabilite.md` : réponses à la partie D.
