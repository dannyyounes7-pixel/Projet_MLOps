"""cancer_monitoring_pipeline.py - Bonus 1 : entraînement continu avec contrôle de la dérive.

préparer -> contrôler la dérive -> entraîner -> enregistrer si meilleur

Comme au TP 3 : si le nouveau lot ressemble aux données du dernier entraînement
(data/reference.csv), check_drift renvoie False et les tâches suivantes sont ignorées (skipped).
Chaque contrôle est un run MLflow dans l'expérience « cancer-monitoring ».
Le DAG cancer_pipeline (niveau 1) reste inchangé.
"""
import sys
from datetime import datetime

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import Param, dag, task

BASE = "/opt/airflow"                 # dossier du projet dans le conteneur
sys.path.insert(0, f"{BASE}/scripts")  # pour importer les fonctions des scripts

CLEAN = "data/cancer_clean.csv"       # données préparées du lot en cours
REFERENCE = "data/reference.csv"      # données du dernier entraînement


@dag(
    schedule="@monthly",              # chaque mois, un nouveau lot de patientes arrive
    start_date=datetime(2026, 11, 1),
    catchup=False,
    tags=["mlops", "projet-final", "bonus-monitoring"],
    params={
        "raw_file": Param("data/wdbc.csv", type="string",
                          description="Fichier brut du lot à traiter (ex. data/lot_normal.csv, data/lot_derive.csv)"),
        "drift_threshold": Param(0.2, type="number",
                                 description="Seuil de dérive au-delà duquel on réentraîne"),
    },
)
def cancer_monitoring_pipeline():

    # 1. Préparer le lot reçu
    prepare = BashOperator(
        task_id="prepare_data",
        bash_command=f"python scripts/prepare_data.py --raw {{{{ params.raw_file }}}} --out {CLEAN}",
        cwd=BASE,
    )

    # 2. Monitoring : pas de dérive -> les tâches suivantes sont sautées (skipped)
    @task.short_circuit
    def check_drift(params=None):
        from check_drift import check_drift as compute
        return compute(f"{BASE}/{CLEAN}", f"{BASE}/{REFERENCE}", params["drift_threshold"])

    # 3. Entraîner un challenger avec le réglage retenu
    train = BashOperator(
        task_id="train",
        bash_command=f"python scripts/train.py --data {CLEAN} --model logreg --class_weight balanced",
        cwd=BASE,
    )

    # 4. Champion / challenger ; le lot devient la nouvelle référence
    @task
    def register_if_better():
        from register_if_better import register_if_better as decide
        decide(f"{BASE}/{CLEAN}", f"{BASE}/{REFERENCE}")

    prepare >> check_drift() >> train >> register_if_better()


cancer_monitoring_pipeline()
