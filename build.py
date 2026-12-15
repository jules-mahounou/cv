#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py — génère index.html à partir de data/cv.json

  python build.py

Contenu dans data/cv.json, design dans assets/css/style.css.
Reproduit le modèle : bande verte 25 % + bandeau avatar/nom sur chaque page.
"""
import json, html, math, os, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "cv.json")
OUT  = os.path.join(ROOT, "index.html")

SITE_URL = "https://jules-mahounou.github.io/cv/"

# Budgets de hauteur (px) de la zone de contenu
BUDGET_COVER = 840    # colonne de droite de la couverture
BUDGET_CONT  = 905    # pages suivantes (colonne de droite, bande à gauche)

def esc(s): return html.escape(str(s or ""), quote=True)

ICONS = {
 "lieu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 21s7-5.6 7-11a7 7 0 10-14 0c0 5.4 7 11 7 11z"/><circle cx="12" cy="10" r="2.6"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>',
 "tel":  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 5c0 8 7 15 15 15l0-3.5-4-1.5-2 2a12 12 0 01-6-6l2-2L11 5 7.5 5 4 5z"/></svg>',
}

def lines(txt, per): return max(1, math.ceil(len(str(txt or "")) / per))
def h_exp(e):
    h = lines(e["titre"], 40) * 20 + 17 + 14
    for p in e.get("points", []): h += lines(p, 56) * 17 + 3
    return h
def h_mission(m):   return lines(m["role"], 42) * 19 + 14
def h_formation(f): return lines(f["titre"], 42) * 19 + 17 + 12
def h_title():      return 56

# ---------- blocs ----------
def render_exp(e):
    org, lieu, date = esc(e.get("entreprise","")), esc(e.get("lieu","")), esc(e.get("date",""))
    meta = org + (", " + lieu if lieu else "")
    if date: meta += ' <span class="sep">|</span> <em>' + date + '</em>'
    pts = "".join("<li>%s</li>" % esc(p) for p in e.get("points", []))
    pts = ('<ul class="exp-points">%s</ul>' % pts) if pts else ""
    return '<article class="exp"><h4 class="exp-title">%s</h4><p class="exp-meta">%s</p>%s</article>' % (esc(e["titre"]), meta, pts)

def render_mission(m):
    return '<div class="mission"><span class="m-role">%s</span><span class="m-org">%s</span></div>' % (esc(m["role"]), esc(m.get("org","")))

def render_formation(f):
    meta = esc(f.get("etab",""))
    if f.get("annee"): meta += " | " + esc(f["annee"])
    return '<div class="formation"><h4 class="f-title">%s</h4><p class="f-meta">%s</p></div>' % (esc(f["titre"]), meta)

def render_ref(r):
    contact = esc(r.get("tel",""))
    if r.get("email"): contact += ("<br>" if contact else "") + esc(r["email"])
    return '<div class="ref-card"><h4>%s</h4><p class="r-poste">%s</p><p class="r-contact">%s</p></div>' % (esc(r["nom"]), esc(r.get("poste","")), contact)

def title(t): return '<h3 class="section-title">%s</h3>' % esc(t)

def header(cv, cover=False):
    cls = "head--cover" if cover else "head--mini"
    nom_tag, pre_tag = ("h1","h2") if cover else ("p","p")
    return ('<header class="head %s"><div class="photo-pill"></div>'
            '<img class="photo" src="assets/img/photo.jpg" alt="Photo de %s %s">'
            '<div class="namebox"><%s class="nom">%s</%s><%s class="prenoms">%s</%s></div></header>'
            % (cls, esc(cv["nom"]), esc(cv["prenoms"]),
               nom_tag, esc(cv["nom"]), nom_tag, pre_tag, esc(cv["prenoms"]), pre_tag))

# ---------- construction ----------
def build():
    with open(DATA, encoding="utf-8") as f:
        cv = json.load(f)

    # --- colonne infos (couverture) ---
    contact = "".join('<div class="contact-line">%s<span>%s</span></div>'
                      % (ICONS.get(c.get("icone","lieu"), ICONS["lieu"]), esc(c["texte"])) for c in cv["coordonnees"])
    skills   = "".join("<li>%s</li>" % esc(s) for s in cv["competences"])
    langages = "".join("<li>%s</li>" % esc(l) for l in cv["langages"])
    langues  = "".join('<li><b>%s</b> : %s</li>' % (esc(l["langue"]), esc(l["niveau"])) for l in cv["langues"])
    sidebar = ('<aside class="sidebar">'
      '<div class="pill">COORDONNÉES</div><div class="card">%s</div>'
      '<div class="pill">COMPÉTENCES</div><div class="card"><ul class="skills">%s</ul></div>'
      '<div class="pill">LANGAGES</div><div class="card"><ul class="langages">%s</ul></div>'
      '<div class="pill">LANGUES</div><div class="card"><ul class="langues">%s</ul></div></aside>'
      % (contact, skills, langages, langues))

    # --- couverture : experiences qui tiennent dans la colonne droite ---
    exps = cv["experiences"]
    cover_exps, overflow, used = [], [], 0
    for i, e in enumerate(exps):
        h = h_exp(e)
        if used + h <= BUDGET_COVER or not cover_exps:
            cover_exps.append(render_exp(e)); used += h
        else:
            overflow = exps[i:]; break

    # --- flux des pages suivantes ---
    flow = [("item", render_exp(e), h_exp(e)) for e in overflow]
    if cv.get("missions_conseil"):
        flow.append(("title", title("Missions de conseil"), h_title()))
        flow += [("item", render_mission(m), h_mission(m)) for m in cv["missions_conseil"]]
    if cv.get("formations"):
        flow.append(("title", title("Formations"), h_title()))
        flow += [("item", render_formation(f), h_formation(f)) for f in cv["formations"]]

    # nombre de pages nécessaire (remplissage simple au budget)
    def greedy_count(budget):
        cnt, used = 1, 0
        for i,(typ,_,h) in enumerate(flow):
            extra = flow[i+1][2] if (typ=="title" and i+1<len(flow)) else 0
            if used and used + h + extra > budget:
                cnt += 1; used = 0
            used += h
        return cnt
    total = sum(h for _,_,h in flow)
    N = greedy_count(BUDGET_CONT) if flow else 1
    target = total / N if N else total          # hauteur visée par page -> pages équilibrées

    pages, cur, used = [], [], 0
    for i,(typ,frag,h) in enumerate(flow):
        extra = flow[i+1][2] if (typ=="title" and i+1<len(flow)) else 0
        over_budget = used + h + extra > BUDGET_CONT
        reached_target = used >= target and len(pages) < N - 1
        if cur and (over_budget or reached_target):
            pages.append(cur); cur, used = [], 0
        cur.append(frag); used += h
    if cur: pages.append(cur)
    if not pages: pages = [[]]

    # --- références sur la bande de la 1re page de suite ---
    refs_html = ""
    if cv.get("references"):
        refs_html = ('<div class="refs-on-band"><div class="refs-title">RÉFÉRENCES</div>%s</div>'
                     % "".join(render_ref(r) for r in cv["references"]))

    # --- HTML couverture : colonne gauche posée SUR la bande verte 25 % ---
    page_cover = ('<section class="page page--cover">'
                  '<div class="band"><div class="band-inner band-inner--cover">%s</div></div>'
                  '%s'
                  '<main class="maincol"><h3 class="section-title">Expériences professionnelles</h3>%s</main>'
                  '</section>'
                  % (sidebar, header(cv, cover=True), "\n".join(cover_exps)))

    # --- pages de suite ---
    cont = ""
    for idx, blocks in enumerate(pages):
        band_inner = ('<div class="band-inner">%s</div>' % refs_html) if idx == 0 and refs_html else ""
        cont += ('<section class="page page--cont"><div class="band">%s</div>%s'
                 '<main class="maincol">%s</main></section>'
                 % (band_inner, header(cv, cover=False), "\n".join(blocks)))

    stamp = datetime.date.today().isoformat()
    full_name = "%s %s" % (cv["nom"], cv["prenoms"])
    desc = "Curriculum Vitæ de %s — %s." % (full_name, ", ".join(cv.get("competences", []))[:120] or "Développeur & designer")
    kw = ", ".join(cv.get("competences", []) + cv.get("langages", []) + [full_name, "CV", "Bénin", "développeur", "designer"])

    head = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CV — {name}</title>
<meta name="description" content="{desc}">
<meta name="keywords" content="{kw}">
<meta name="author" content="{name}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#15614c">
<link rel="canonical" href="{url}">

<!-- Favicon / icônes -->
<link rel="icon" href="assets/img/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/img/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="assets/img/favicon-16.png">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="CV Jules T.">
<meta name="application-name" content="CV Jules T.">

<!-- Open Graph (Facebook, LinkedIn, WhatsApp) -->
<meta property="og:type" content="profile">
<meta property="og:site_name" content="CV — {name}">
<meta property="og:title" content="CV — {name}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="fr_FR">
<meta property="og:image" content="{url}assets/img/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="profile:first_name" content="{prenoms}">
<meta property="profile:last_name" content="{nom}">

<!-- Twitter / X -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="CV — {name}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{url}assets/img/og-image.jpg">

<!-- Données structurées (référencement) -->
<script type="application/ld+json">
{{
  "@context":"https://schema.org","@type":"Person",
  "name":"{name}","givenName":"{prenoms}","familyName":"{nom}",
  "jobTitle":"Lead Dev — Développeur logiciel, web & mobile, designer",
  "url":"{url}","image":"{url}assets/img/apple-touch-icon.png",
  "email":"mailto:julesmahounou1@gmail.com",
  "address":{{"@type":"PostalAddress","addressLocality":"Abomey-Calavi","addressCountry":"BJ"}},
  "knowsLanguage":["fr","en","fon"]
}}
</script>

<!-- Généré par build.py le {stamp} — éditer data/cv.json, pas ce fichier -->
<link rel="stylesheet" href="assets/css/style.css">
</head>
<body>
<div class="toolbar">
  <button id="dl-pdf" class="btn" title="Enregistrer au format PDF">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3v12m0 0l-4-4m4 4l4-4"/><path d="M5 21h14"/></svg>
    Télécharger en PDF
  </button>
</div>
<div class="doc">
{cover}
{cont}
</div>
<script src="assets/js/download.js"></script>
</body>
</html>
""".format(name=esc(full_name), desc=esc(desc), kw=esc(kw), url=SITE_URL,
           nom=esc(cv["nom"]), prenoms=esc(cv["prenoms"]), stamp=stamp,
           cover=page_cover, cont=cont)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(head)
    print("index.html généré — couverture (%d exp.) + %d page(s) de suite" % (len(cover_exps), len(pages)))

if __name__ == "__main__":
    build()
