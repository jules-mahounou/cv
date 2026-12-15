#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_lettre.py — génère une page HTML par lettre à partir des fichiers
lettres/*.json, à la charte du CV, plus une page index lettres/index.html.

  python build_lettre.py

Le corps (champ "corps") accepte un formatage simple :
  **gras**            __italique__
  ligne vide          = nouveau paragraphe
  retour simple       = saut de ligne
  lignes « - … »      = liste à puces
"""
import json, html, re, os, glob, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
LET_DIR = os.path.join(ROOT, "lettres")
DATA = os.path.join(ROOT, "data", "cv.json")
SITE_URL = "https://jules-mahounou.github.io/cv/"
ROLE = "Développeur logiciel & designer · Responsable du développement"

MOIS = ["janvier","février","mars","avril","mai","juin","juillet","août",
        "septembre","octobre","novembre","décembre"]

def esc(s): return html.escape(str(s or ""), quote=True)

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"__(.+?)__", r"<em>\1</em>", s)
    return s

def fmt(text):
    blocks = []
    for para in re.split(r"\n\s*\n", (text or "").strip()):
        nonempty = [l for l in para.split("\n") if l.strip()]
        if nonempty and all(l.strip().startswith("- ") for l in nonempty):
            items = "".join("<li>%s</li>" % inline(l.strip()[2:].strip()) for l in nonempty)
            blocks.append("<ul>%s</ul>" % items)
        else:
            blocks.append("<p>%s</p>" % "<br>".join(inline(l) for l in para.split("\n")))
    return "\n".join(blocks)

def today_fr():
    d = datetime.date.today()
    return "%d %s %d" % (d.day, MOIS[d.month - 1], d.year)

def sender(cv):
    nom = cv["nom"]
    prenoms = cv["prenoms"].title()
    name = "%s %s" % (nom, prenoms)
    loc = mail = ""
    tels = []
    for c in cv.get("coordonnees", []):
        ic, t = c.get("icone"), c.get("texte", "")
        if ic == "lieu": loc = t
        elif ic == "mail": mail = t
        elif ic == "tel": tels.append(t)
    return name, loc, mail, tels

def page(cv, data, name, loc, mail, tels, ver):
    objet = data.get("objet", "")
    lieu = data.get("lieu", loc or "")
    date = data.get("date") or today_fr()
    place_line = (("%s, le %s" % (lieu, date)) if lieu else ("Le %s" % date))
    dest = "".join("<span>%s</span>" % esc(x) for x in data.get("destinataire", []))
    appel = data.get("appel", "Madame, Monsieur,")
    corps = fmt(data.get("corps", ""))
    politesse = data.get("politesse",
        "Je vous prie d'agréer, Madame, Monsieur, l'expression de mes salutations distinguées.")
    # En-tête : par défaut l'expéditeur est le titulaire du CV (lettres de
    # motivation). Une lettre de recommandation peut surcharger l'en-tête
    # (expediteur / expediteur_role / expediteur_contact) pour l'émettre au
    # nom d'une entreprise ou d'un tiers.
    lh_name = data.get("expediteur", name)
    lh_role = data.get("expediteur_role", ROLE)
    sig = data.get("signataire", name)
    sig_t = data.get("signataire_titre", ROLE)

    ICO = {"mail": "✉", "tel": "☎", "lieu": "⚲", "web": "🌐", "site": "🌐"}
    contact_bits = []
    exp_contact = data.get("expediteur_contact")
    if exp_contact:
        for c in exp_contact:
            contact_bits.append('<span class="ic">%s</span> %s'
                                % (ICO.get(c.get("icone", ""), "•"), esc(c.get("texte", ""))))
    else:
        if mail: contact_bits.append('<span class="ic">✉</span> %s' % esc(mail))
        if tels: contact_bits.append('<span class="ic">☎</span> %s' % esc(" · ".join(tels)))
        if loc:  contact_bits.append('<span class="ic">⚲</span> %s' % esc(loc))
    contact = "<br>".join(contact_bits)

    return """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lettre — {objet} — {lh_name}</title>
<meta name="description" content="{objet} — {lh_name}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#15614c">
<link rel="icon" href="../assets/img/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="../assets/img/favicon-32.png">
<link rel="apple-touch-icon" href="../assets/img/apple-touch-icon.png">
<link rel="stylesheet" href="../assets/css/style.css?v={ver}">
</head>
<body>
<div class="toolbar">
  <button id="dl-pdf" class="btn" title="Enregistrer au format PDF">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3v12m0 0l-4-4m4 4l4-4"/><path d="M5 21h14"/></svg>
    Télécharger en PDF
  </button>
</div>
<div class="doc">
  <section class="page page--lettre">
    <header class="lh">
      <div class="lh-id">
        <div class="lh-name">{lh_name}</div>
        <div class="lh-role">{lh_role}</div>
      </div>
      <div class="lh-contact">{contact}</div>
    </header>
    <span class="l-place">{place}</span>
    <div class="l-dest">{dest}</div>
    <p class="l-objet"><b>Objet :</b> {objet}</p>
    <p class="l-appel">{appel}</p>
    <div class="l-body">{corps}</div>
    <p class="l-politesse">{politesse}</p>
    <div class="l-sign"><span class="l-sign-name">{sig}</span><span class="l-sign-title">{sig_t}</span></div>
  </section>
</div>
<script src="../assets/js/download.js?v={ver}"></script>
</body>
</html>
""".format(objet=esc(objet), lh_name=esc(lh_name), lh_role=esc(lh_role), contact=contact,
           place=esc(place_line), dest=dest, appel=esc(appel), corps=corps,
           politesse=esc(politesse), sig=esc(sig), sig_t=esc(sig_t), ver=ver)

def index_page(cv, name, items, ver):
    cards = ""
    for stem, objet in items:
        cards += ('<a class="card" href="%s.html"><span class="t">%s</span>'
                  '<span class="d">%s.html</span></a>' % (esc(stem), esc(objet or stem), esc(stem)))
    return """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lettres — {name}</title>
<meta name="theme-color" content="#15614c">
<link rel="icon" href="../assets/img/favicon.ico" sizes="any">
<link rel="stylesheet" href="../assets/css/style.css?v={ver}">
</head>
<body>
<div class="lx">
  <h1>Lettres</h1>
  <p class="sub">{name} — bibliothèque de lettres. <a href="../" style="color:#15614c">← Retour au CV</a></p>
  {cards}
</div>
</body>
</html>
""".format(name=esc(name), cards=cards, ver=ver)

def build():
    with open(DATA, encoding="utf-8") as f:
        cv = json.load(f)
    name, loc, mail, tels = sender(cv)
    ver = datetime.datetime.now().strftime("%Y%m%d%H%M%S")

    os.makedirs(LET_DIR, exist_ok=True)
    items = []
    for path in sorted(glob.glob(os.path.join(LET_DIR, "*.json"))):
        stem = os.path.splitext(os.path.basename(path))[0]
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        with open(os.path.join(LET_DIR, stem + ".html"), "w", encoding="utf-8") as f:
            f.write(page(cv, data, name, loc, mail, tels, ver))
        items.append((stem, data.get("objet", "")))

    with open(os.path.join(LET_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_page(cv, name, items, ver))

    print("%d lettre(s) générée(s) + index" % len(items))

if __name__ == "__main__":
    build()
