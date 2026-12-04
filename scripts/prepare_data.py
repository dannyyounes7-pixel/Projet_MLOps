"""prepare_data.py - Préparation du jeu Breast Cancer Wisconsin Diagnostic (WDBC, UCI).

Le fichier brut wdbc.data n'a pas d'en-tête : on nomme les 32 colonnes d'après wdbc.names
(identifiant, diagnostic, puis 10 mesures du noyau x 3 statistiques : moyenne, erreur type, pire valeur).
La cible « diagnosis » (M = maligne, B = bénigne) devient une cible binaire « malignant ».
"""
import argparse

import pandas as pd

TARGET = "malignant"

MESURES = ["radius", "texture", "perimeter", "area", "smoothness", "compactness",
           "concavity", "concave_points", "symmetry", "fractal_dimension"]
COLUMNS = ["id", "diagnosis"] + [f"{m}_{stat}" for stat in ["mean", "se", "worst"] for m in MESURES]


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", default="data/wdbc.csv")
    parser.add_argument("--out", default="data/cancer_clean.csv")
    return parser.parse_args()


def main():
    args = parse_args()
    # Pas d'en-tête dans le fichier brut ; l'identifiant du patient sert d'index
    df = pd.read_csv(args.raw, header=None, names=COLUMNS, index_col="id")
    df[TARGET] = (df["diagnosis"] == "M").astype(int)   # 1 = tumeur maligne
    df = df.drop(columns=["diagnosis"])                  # remplacée par la cible binaire

    assert df.shape[1] == 31, f"31 colonnes attendues (30 mesures + cible), {df.shape[1]} trouvées"
    assert TARGET in df.columns, f"Colonne cible '{TARGET}' introuvable"
    assert df.isna().sum().sum() == 0, "Valeurs manquantes détectées"
    assert set(df[TARGET].unique()) <= {0, 1}, "La cible doit valoir 0 ou 1"

    df.to_csv(args.out)
    print(f"{df.shape[0]} lignes, {df.shape[1]} colonnes, "
          f"taux de tumeurs malignes = {df[TARGET].mean():.1%} -> {args.out}")


if __name__ == "__main__":
    main()
