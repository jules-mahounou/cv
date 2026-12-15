#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Crée une nouvelle lettre (fichier lettres/<nom>.json) à partir d'un
formulaire, puis régénère les pages lettres/*.html + l'index.

Appelé par le workflow GitHub « Ajouter une lettre » (champs du formulaire
en variables d'environnement INPUT_*), ou en local :

  INPUT_TYPE="recommandation" INPUT_OBJET="Lettre de recommandation — Jules" \\
  INPUT_CORPS="Para 1.\\n\\nPara 2.\\n\\n- une puce\\n- autre puce" \\
  INPUT_EXPEDITEUR="DATA TECHNOLOGIES" INPUT_SIGNATAIRE="[Nom]" \\
  python scripts/add_lettre.py

Deux sens possibles (champ TYPE) :
  - "motivation"      : moi -> entreprise (en-tête = toi, par défaut)
  - "recommandation"  : un référent -> moi (en-tête = l'entreprise/le référent)

Dans CORPS : **gras**, __italique__, ligne vide = nouveau paragraphe,
lignes « - … » = liste. On peut taper \\n pour un saut de ligne et \\n\\n
pour un nouveau paragraphe (pratique dans un champ sur une seule ligne).
"""
import json, os, sys, re, subprocess, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LET_DIR = os.path.join(ROOT, "lettres")

def env(name, default=""):
    return (os.environ.get(name) or default).strip()

def unesc(s):
    # permet de taper \n et \n\n dans un champ sur une seule ligne
    return s.replace("\\n", "\n")

def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s or "lettre"

def split_lines(s):
    parts = re.split(r"[\n;]+", s)
    return [p.strip() for p in parts if p.strip()]

def parse_contact(s):
    # entrées « icone|texte » séparées par des ; ou des retours à la ligne
    out = []
    for item in split_lines(s):
        if "|" in item:
            ic, tx = item.split("|", 1)
            out.append({"icone": ic.strip(), "texte": tx.strip()})
        else:
            out.append({"icone": "", "texte": item})
    return out

def main():
    objet = env("INPUT_OBJET")
    corps = unesc(env("INPUT_CORPS"))
    if not objet or not corps:
        print("ERREUR : l'objet (INPUT_OBJET) et le corps (INPUT_CORPS) sont obligatoires.", file=sys.stderr)
        sys.exit(1)

    typ = env("INPUT_TYPE", "motivation").lower()
    data = {"objet": objet}

    # en-tête : surcharge uniquement pour une recommandation (référent -> moi)
    if typ.startswith("recomm"):
        if env("INPUT_EXPEDITEUR"):         data["expediteur"] = env("INPUT_EXPEDITEUR")
        if env("INPUT_EXPEDITEUR_ROLE"):    data["expediteur_role"] = env("INPUT_EXPEDITEUR_ROLE")
        if env("INPUT_EXPEDITEUR_CONTACT"): data["expediteur_contact"] = parse_contact(env("INPUT_EXPEDITEUR_CONTACT"))

    if env("INPUT_LIEU"):        data["lieu"] = env("INPUT_LIEU")
    if env("INPUT_DATE"):        data["date"] = env("INPUT_DATE")
    if env("INPUT_DESTINATAIRE"):data["destinataire"] = split_lines(env("INPUT_DESTINATAIRE"))
    if env("INPUT_APPEL"):       data["appel"] = env("INPUT_APPEL")

    data["corps"] = corps

    if env("INPUT_POLITESSE"):        data["politesse"] = env("INPUT_POLITESSE")
    if env("INPUT_SIGNATAIRE"):       data["signataire"] = env("INPUT_SIGNATAIRE")
    if env("INPUT_SIGNATAIRE_TITRE"): data["signataire_titre"] = env("INPUT_SIGNATAIRE_TITRE")

    # nom de fichier : champ fourni, sinon dérivé de l'objet
    stem = slugify(env("INPUT_FICHIER") or objet)
    path = os.path.join(LET_DIR, stem + ".json")
    if os.path.exists(path) and not env("INPUT_ECRASER", "").lower().startswith(("o", "y", "true", "1")):
        print("ERREUR : lettres/%s.json existe déjà. Change le nom de fichier ou coche « écraser »." % stem, file=sys.stderr)
        sys.exit(1)

    os.makedirs(LET_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("Lettre créée : lettres/%s.json (type : %s)" % (stem, typ))
    subprocess.run([sys.executable, os.path.join(ROOT, "build_lettre.py")], check=True)

if __name__ == "__main__":
    main()
