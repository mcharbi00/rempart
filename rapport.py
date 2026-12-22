"""Compare deux audits et écrit un rapport en Markdown.

Usage : python3 rapport.py avant.json apres.json > rapport.md
"""

import json
import sys


def compter(audit):
    reussies = sum(regle["ok"] for regle in audit)
    return f"{reussies}/{len(audit)}"


def creer_rapport(avant, apres):
    lignes = [
        "# Rapport de durcissement",
        "",
        f"Règles respectées : **{compter(avant)}** avant, **{compter(apres)}** après.",
        "",
        "| Règle | Guide ANSSI | Avant | Après |",
        "|---|---|---|---|",
    ]
    for regle_avant, regle_apres in zip(avant, apres, strict=True):
        etat_avant = "✅" if regle_avant["ok"] else "❌"
        etat_apres = "✅" if regle_apres["ok"] else "❌"
        lignes.append(
            f"| {regle_avant['regle']} | {regle_avant['anssi']} | {etat_avant} | {etat_apres} |"
        )
    return "\n".join(lignes)


def lire_json(chemin):
    with open(chemin, encoding="utf-8") as fichier:
        return json.load(fichier)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage : python3 rapport.py avant.json apres.json")
    print(creer_rapport(lire_json(sys.argv[1]), lire_json(sys.argv[2])))
