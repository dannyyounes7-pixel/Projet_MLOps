# Groupe X – Breast Cancer Wisconsin (Diagnostic)

Membres et rôles : ...
Lien de la vidéo : ...
Lien du code (DagsHub ou GitHub) : https://github.com/dannyyounes7-pixel/Projet_MLOps
Lien de l'interface MLflow (DagsHub) : https://dagshub.com/<utilisateur>/cancer-mlops.mlflow

## Données

- Source : UCI Machine Learning Repository, *Breast Cancer Wisconsin (Diagnostic)* (fichier `wdbc.data`, renommé `data/wdbc.csv`).
- 569 patientes, 30 mesures des noyaux cellulaires (moyenne, erreur type et pire valeur de 10 caractéristiques), calculées sur une image de ponction à l'aiguille fine.
- Cible : `malignant` (1 = tumeur maligne, 0 = bénigne), créée à partir de la colonne `diagnosis` (M/B).
- Proportion de cas positifs : **37,3 %** (212 malignes, 357 bénignes).
- `prepare_data.py` : le fichier brut n'a pas d'en-tête, on nomme donc les 32 colonnes d'après `wdbc.names`. L'identifiant sert d'index, et `diagnosis` est remplacée par la cible binaire. Contrôles : 31 colonnes, cible présente, aucune valeur manquante, cible en 0/1.

## Métrique

**Le recall de la classe « maligne ».** Un faux négatif (une tumeur maligne classée bénigne) retarde le traitement d'un cancer. Un faux positif entraîne seulement des examens complémentaires. On cherche donc d'abord à rater le moins de cancers possible. `register_if_better.py` compare le champion et le challenger sur ce recall.

## Résultats

Deux runs dans l'expérience MLflow `cancer`, sur le même découpage (test = 30 %, 171 patientes dont 64 malignes) :

| Run | Réglage | Recall | Précision | F1 | Accuracy |
|---|---|---|---|---|---|
| `logreg-none` | régression logistique, `class_weight=none` | 0,938 | 0,984 | 0,960 | 0,971 |
| `logreg-balanced` | régression logistique, `class_weight=balanced` | **0,953** | 0,984 | 0,968 | 0,977 |

Réglage retenu : **`--model logreg --class_weight balanced`** (3 cancers manqués au lieu de 4, sans perte de précision). C'est celui que lance la tâche `train` du DAG.

Champion / challenger : au 1er lancement du DAG, aucun champion n'existe, et le modèle devient `cancer-model` version 1 avec l'alias `champion`. Au 2ᵉ lancement, le challenger est entraîné sur les mêmes données, avec le même découpage (`random_state=42`) et le même réglage : il obtient exactement le même recall. Or la règle demande d'être **strictement** meilleur (`challenger_score > champion_score`), donc le champion reste en service et aucune nouvelle version n'est créée.

## Bonus réalisés

...

## Difficultés rencontrées et solutions

- Fichier brut sans en-tête et avec une colonne d'identifiant, contrairement aux fichiers des fiches. Solution : liste des noms de colonnes construite d'après `wdbc.names`, et identifiant utilisé comme index.
- ...

---

### Lancer le projet

1. Copier `.env.example` en `.env` et remplir les 3 variables MLflow (dépôt DagsHub `cancer-mlops`).
2. Placer `wdbc.csv` dans `data/`.
3. `docker compose build`, puis `docker compose up airflow-init`, puis `docker compose up -d`
4. Interface Airflow : http://localhost:8080 (airflow / airflow), DAG `cancer_pipeline`.

Pipeline : `prepare_data -> train -> register_if_better`
