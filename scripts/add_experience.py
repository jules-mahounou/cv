#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ajoute une expérience dans data/cv.json puis régénère index.html.

Appelé par le workflow GitHub « Ajouter une expérience » (les champs du
formulaire arrivent en variables d'environnement INPUT_*), ou en local :

  INPUT_TITRE="Lead Dev" INPUT_ENTREPRISE="DATA TECHNOLOGIES" \\
  INPUT_LIEU="Cotonou" INPUT_DATE="2026" \\
  INPUT_POINTS="Première puce
  Deuxième puce" INPUT_POSITION="haut" python scripts/add_experience.py
"""
import json, os, sys, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "cv.json")

def env(name, default=""):
    return (os.environ.get(name) or default).strip()

def main():
    titre = env("INPUT_TITRE")
    if not titre:
        print("ERREUR : le titre est obligatoire (INPUT_TITRE).", file=sys.stderr)
        sys.exit(1)

    # une puce par ligne non vide
    points = [l.strip() for l in env("INPUT_POINTS").splitlines() if l.strip()]

    exp = {
        "titre": titre,
        "entreprise": env("INPUT_ENTREPRISE"),
        "lieu": env("INPUT_LIEU"),
        "date": env("INPUT_DATE"),
        "points": points,
    }

    with open(DATA, encoding="utf-8") as f:
        cv = json.load(f)

    position = env("INPUT_POSITION", "haut").lower()
    if position.startswith("bas"):
        cv["experiences"].append(exp)
    else:
        cv["experiences"].insert(0, exp)

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(cv, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("Expérience ajoutée (%s) : %s" % (position, titre))

    # régénère index.html
    subprocess.run([sys.executable, os.path.join(ROOT, "build.py")], check=True)

if __name__ == "__main__":
    main()
