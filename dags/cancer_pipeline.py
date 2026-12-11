"""cancer_pipeline.py - Projet final : pipeline MLOps sur le jeu Breast Cancer Wisconsin (Diagnostic).

préparer -> entraîner -> enregistrer si meilleur

Airflow orchestre (quand, dans quel ordre, relances, logs) ;
MLflow garde la mémoire (runs, métriques, modèles).
Le DAG ne contient pas de machine learning : il appelle les scripts de scripts/.
"""
import sys
from datetime import datetime

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import Param, dag, task

BASE = "/opt/airflow"                 # dossier du projet dans le conteneur
sys.path.insert(0, f"{BASE}/scripts")  # pour importer les fonctions des scripts

CLEAN = "data/cancer_clean.csv"       # données préparées du lot en cours
REFERENCE = "data/reference.csv"      # données du dernier entraînement (servira au bonus dérive)


@dag(
    schedule="@monthly",              # chaque mois, un nouveau lot de patientes arrive
    start_date=datetime(2026, 11, 1),
    catchup=False,
    tags=["mlops", "projet-final"],
    # Paramètres modifiables au lancement (bouton « Déclencher » de l'interface)
    params={
        "raw_file": Param("data/wdbc.csv", type="string",
                          description="Fichier brut du lot à traiter"),
        # Bonus 3 : liste déroulante dans le formulaire « Déclencher » (enum)
        "model": Param("logreg", type="string", enum=["logreg", "rf"],
                       description="Algorithme entraîné : régression logistique ou RandomForest"),
    },
)
def cancer_pipeline():

    # 1. Préparer : fichier brut -> données propres, avec les contrôles de prepare_data.py
    prepare = BashOperator(
        task_id="prepare_data",
        bash_command=f"python scripts/prepare_data.py --raw {{{{ params.raw_file }}}} --out {CLEAN}",
        cwd=BASE,
    )

    # 2. Entraîner avec le réglage retenu (class_weight balanced) ; l'algorithme vient
    #    du paramètre « model » choisi au lancement, comme raw_file pour prepare_data
    train = BashOperator(
        task_id="train",
        bash_command=(f"python scripts/train.py --data {CLEAN} "
                      "--model {{ params.model }} --class_weight balanced"),
        cwd=BASE,
    )

    # 3. Champion / challenger : on ne déplace l'alias que si le nouveau modèle fait mieux
    @task
    def register_if_better():
        from register_if_better import register_if_better as decide
        decide(f"{BASE}/{CLEAN}", f"{BASE}/{REFERENCE}")

    prepare >> train >> register_if_better()


cancer_pipeline()
