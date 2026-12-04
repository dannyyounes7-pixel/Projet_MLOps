"""simulate_batch.py - Fabrique un « nouveau lot » de patientes pour la démonstration du monitoring (bonus 1).

  --mode normal : 400 patientes tirées au hasard dans le fichier d'origine (pas de dérive)
  --mode derive : même tirage, puis un nouvel appareil d'imagerie mal calibré :
                  toutes les mesures de taille du noyau (radius, perimeter, area) sont gonflées de 15 %.
Le fichier produit a le même format brut que l'original (sans en-tête, id + M/B en tête) :
il passe donc par prepare_data.py comme un vrai fichier reçu du laboratoire.
"""
import argparse

import pandas as pd

from prepare_data import COLUMNS

TAILLE = ("radius_", "perimeter_", "area_")


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", default="data/wdbc.csv")
    parser.add_argument("--mode", default="normal", choices=["normal", "derive"])
    parser.add_argument("--out", default=None)
    return parser.parse_args()


def main():
    args = parse_args()
    out = args.out or f"data/lot_{args.mode}.csv"

    raw = pd.read_csv(args.raw, header=None, names=COLUMNS)
    lot = raw.sample(n=400, random_state=7)

    if args.mode == "derive":
        cols = [c for c in lot.columns if c.startswith(TAILLE)]
        lot[cols] = (lot[cols] * 1.15).round(4)

    lot.to_csv(out, header=False, index=False)   # même format brut que wdbc.data
    print(f"{len(lot)} patientes, taux de tumeurs malignes = {(lot['diagnosis'] == 'M').mean():.1%} -> {out}")


if __name__ == "__main__":
    main()
