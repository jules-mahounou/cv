#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ajoute un poste sous une société dans data/cv.json puis régénère index.html.

Appelé par le workflow GitHub « Ajouter une expérience » (champs du
formulaire en variables d'environnement INPUT_*), ou en local :

  INPUT_ENTREPRISE="DATA TECHNOLOGIES" INPUT_TITRE="Lead Dev" \\
  INPUT_DATE="2026" INPUT_LIEU="Cotonou" \\
  INPUT_POINTS="Première puce
  Deuxième puce" INPUT_POSITION="haut" python scripts/add_experience.py

Si la société existe déjà, le poste est ajouté dans son groupe ; sinon un
nouveau groupe société est créé (avec le lieu).
"""
import json, os, sys, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "cv.json")

def env(name, default=""):
    return (os.environ.get(name) or default).strip()

def main():
    titre = env("INPUT_TITRE")
    entreprise = env("INPUT_ENTREPRISE")
    if not titre or not entreprise:
        print("ERREUR : le titre (INPUT_TITRE) et la société (INPUT_ENTREPRISE) sont obligatoires.", file=sys.stderr)
        sys.exit(1)

    points = [l.strip() for l in env("INPUT_POINTS").splitlines() if l.strip()]
    poste = {"titre": titre, "date": env("INPUT_DATE"), "points": points}

    with open(DATA, encoding="utf-8") as f:
        cv = json.load(f)
    cv.setdefault("employeurs", [])

    # trouver le groupe société (insensible à la casse)
    grp = next((e for e in cv["employeurs"] if e.get("entreprise", "").strip().lower() == entreprise.lower()), None)
    if grp is None:
        grp = {"entreprise": entreprise, "lieu": env("INPUT_LIEU"), "logo": "", "postes": []}
        cv["employeurs"].insert(0, grp)
        where = "nouvelle société"
    else:
        where = "société existante"

    grp.setdefault("postes", [])
    if env("INPUT_POSITION", "haut").lower().startswith("bas"):
        grp["postes"].append(poste)
    else:
        grp["postes"].insert(0, poste)

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(cv, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("Poste ajouté (%s) sous « %s » : %s" % (where, entreprise, titre))
    subprocess.run([sys.executable, os.path.join(ROOT, "build.py")], check=True)

if __name__ == "__main__":
    main()
