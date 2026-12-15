#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py — génère index.html à partir de data/cv.json

  python build.py

Le contenu vit dans data/cv.json, le design dans assets/css/style.css.
Ce script assemble les deux et répartit automatiquement les expériences
sur des pages A4. Relance-le après chaque modification du JSON (le workflow
GitHub le fait tout seul quand tu ajoutes une expérience).
"""
import json, html, math, os, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "cv.json")
OUT  = os.path.join(ROOT, "index.html")

# Budgets de hauteur (px, A4 @96dpi ~ 1123px de haut)
BUDGET_P1 = 820     # colonne de droite de la page 1 (le reste = en-tête + marges)
BUDGET_PN = 1120    # pages suivantes (pleine largeur)

def esc(s):
    return html.escape(str(s or ""), quote=True)

# ---------- icônes contact ----------
ICONS = {
 "lieu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 21s7-5.6 7-11a7 7 0 10-14 0c0 5.4 7 11 7 11z"/><circle cx="12" cy="10" r="2.6"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>',
 "tel":  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 5c0 8 7 15 15 15l0-3.5-4-1.5-2 2a12 12 0 01-6-6l2-2L11 5 7.5 5 4 5z"/></svg>',
}

# ---------- estimation de hauteur ----------
def lines(txt, per):
    return max(1, math.ceil(len(str(txt or "")) / per))

def h_exp(e):
    h = lines(e["titre"], 48) * 21 + 18 + 17
    for p in e.get("points", []):
        h += lines(p, 58) * 18 + 4
    return h

def h_mission(m):   return lines(m["role"], 52) * 20 + 14
def h_formation(f): return lines(f["titre"], 50) * 20 + 18 + 12
def h_title():      return 58
def h_refs(n):      return math.ceil(n / 2) * 118 + 4

# ---------- rendu des blocs ----------
def render_exp(e):
    org = esc(e.get("entreprise", ""))
    lieu = esc(e.get("lieu", ""))
    date = esc(e.get("date", ""))
    meta = org
    if lieu: meta += ", " + lieu
    if date: meta += ' <span class="sep">|</span> <em>' + date + '</em>'
    pts = "".join("<li>%s</li>" % esc(p) for p in e.get("points", []))
    pts = ('<ul class="exp-points">%s</ul>' % pts) if pts else ""
    return ('<article class="exp"><h4 class="exp-title">%s</h4>'
            '<p class="exp-meta">%s</p>%s</article>'
            % (esc(e["titre"]), meta, pts))

def render_mission(m):
    return ('<div class="mission"><span class="m-role">%s</span>'
            '<span class="m-org">%s</span></div>'
            % (esc(m["role"]), esc(m.get("org", ""))))

def render_formation(f):
    meta = esc(f.get("etab", ""))
    if f.get("annee"): meta += " | " + esc(f["annee"])
    return ('<div class="formation"><h4 class="f-title">%s</h4>'
            '<p class="f-meta">%s</p></div>' % (esc(f["titre"]), meta))

def render_refs(refs):
    cards = ""
    for r in refs:
        contact = esc(r.get("tel", ""))
        if r.get("email"):
            contact += ("<br>" if contact else "") + esc(r["email"])
        cards += ('<div class="ref-card"><h4>%s</h4>'
                  '<p class="r-poste">%s</p>'
                  '<p class="r-contact">%s</p></div>'
                  % (esc(r["nom"]), esc(r.get("poste", "")), contact))
    return '<div class="refs-grid">%s</div>' % cards

def title(txt):
    return '<h3 class="section-title">%s</h3>' % esc(txt)

# ---------- construction ----------
def build():
    with open(DATA, encoding="utf-8") as f:
        cv = json.load(f)

    # --- barre latérale page 1 ---
    contact = "".join(
        '<div class="contact-line">%s<span>%s</span></div>'
        % (ICONS.get(c.get("icone", "lieu"), ICONS["lieu"]), esc(c["texte"]))
        for c in cv["coordonnees"])
    skills = "".join("<li>%s</li>" % esc(s) for s in cv["competences"])
    langages = "".join("<li>%s</li>" % esc(l) for l in cv["langages"])
    langues = "".join('<li><b>%s</b> : %s</li>' % (esc(l["langue"]), esc(l["niveau"]))
                      for l in cv["langues"])

    sidebar = """
      <aside class="sidebar">
        <div class="pill">COORDONNÉES</div>
        <div class="card">{contact}</div>
        <div class="pill">COMPÉTENCES</div>
        <div class="card"><ul class="skills">{skills}</ul></div>
        <div class="pill">LANGAGES</div>
        <div class="card"><ul class="langages">{langages}</ul></div>
        <div class="pill">LANGUES</div>
        <div class="card"><ul class="langues">{langues}</ul></div>
      </aside>""".format(contact=contact, skills=skills, langages=langages, langues=langues)

    accroche = ""
    budget1 = BUDGET_P1
    if cv.get("profil"):
        accroche = '<p class="accroche">%s</p>' % esc(cv["profil"])
        budget1 -= lines(cv["profil"], 95) * 20 + 30

    # --- page 1 : on remplit la colonne de droite avec des expériences ---
    exps = cv["experiences"]
    page1_exps, overflow, used = [], [], 0
    for i, e in enumerate(exps):
        h = h_exp(e)
        if used + h <= budget1 or not page1_exps:
            page1_exps.append(render_exp(e)); used += h
        else:
            overflow = exps[i:]; break

    # --- flux des pages suivantes ---
    flow = []  # (type, html, hauteur)
    for e in overflow:
        flow.append(("item", render_exp(e), h_exp(e)))
    if cv.get("missions_conseil"):
        flow.append(("title", title("Missions de conseil"), h_title()))
        for m in cv["missions_conseil"]:
            flow.append(("item", render_mission(m), h_mission(m)))
    if cv.get("formations"):
        flow.append(("title", title("Formations"), h_title()))
        for f in cv["formations"]:
            flow.append(("item", render_formation(f), h_formation(f)))
    if cv.get("references"):
        flow.append(("title", title("Références"), h_title()))
        flow.append(("item", render_refs(cv["references"]), h_refs(len(cv["references"]))))

    # pagination du flux
    pages, cur, used = [], [], 0
    for i, (typ, frag, h) in enumerate(flow):
        extra = flow[i + 1][2] if (typ == "title" and i + 1 < len(flow)) else 0
        if cur and used + h + extra > BUDGET_PN:
            pages.append(cur); cur, used = [], 0
        cur.append(frag); used += h
    if cur:
        pages.append(cur)

    # --- HTML des pages ---
    page1 = """
    <section class="page page--one">
      <header class="masthead">
        <div class="photo-wrap">
          <div class="photo-pill"></div>
          <img class="photo" src="assets/img/photo.jpg" alt="Photo de {nom}">
        </div>
        <div class="namebox">
          <h1 class="nom">{nom}</h1>
          <h2 class="prenoms">{prenoms}</h2>
        </div>
      </header>
      {accroche}
      <div class="body-grid">
        {sidebar}
        <main class="maincol">
          <h3 class="section-title">Expériences professionnelles</h3>
          {exps}
        </main>
      </div>
    </section>""".format(nom=esc(cv["nom"]), prenoms=esc(cv["prenoms"]),
                         accroche=accroche, sidebar=sidebar,
                         exps="\n".join(page1_exps))

    mini = ('<div class="mini-head"><span class="mini-name">%s %s</span>'
            '<span class="mini-tag">— Curriculum Vitæ</span></div>'
            % (esc(cv["nom"]), esc(cv["prenoms"])))
    cont_pages = ""
    for blocks in pages:
        cont_pages += """
    <section class="page page--cont">
      {mini}
      <main class="maincol full">
        {blocks}
      </main>
    </section>""".format(mini=mini, blocks="\n".join(blocks))

    stamp = datetime.date.today().isoformat()
    doc = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CV — {nom} {prenoms}</title>
<meta name="description" content="Curriculum Vitæ de {nom} {prenoms}">
<!-- Généré par build.py le {stamp} — ne pas éditer à la main, modifier data/cv.json -->
<link rel="stylesheet" href="assets/css/style.css">
</head>
<body>
<div class="toolbar">
  <button id="dl-pdf" class="btn" title="Enregistrer au format PDF">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <path d="M12 3v12m0 0l-4-4m4 4l4-4"/><path d="M5 21h14"/></svg>
    Télécharger en PDF
  </button>
</div>
<div class="doc">
{page1}
{cont_pages}
</div>
<script src="assets/js/download.js"></script>
</body>
</html>
""".format(nom=esc(cv["nom"]), prenoms=esc(cv["prenoms"]), stamp=stamp,
           page1=page1, cont_pages=cont_pages)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(doc)
    print("index.html généré — %d page(s) de suite + page 1 (%d exp. sur la 1re page)"
          % (len(pages), len(page1_exps)))

if __name__ == "__main__":
    build()
