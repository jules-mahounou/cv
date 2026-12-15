#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py — génère index.html à partir de data/cv.json

  python build.py

Expériences regroupées par société (logo + en-tête), profil en tête,
bande verte 25 % + bandeau avatar/nom sur chaque page.
La mise en page (répartition sur les pages A4) est faite par
assets/js/paginate.js, qui mesure le contenu réel dans le navigateur.
"""
import json, html, os, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "cv.json")
OUT  = os.path.join(ROOT, "index.html")

SITE_URL = "https://jules-mahounou.github.io/cv/"

def esc(s): return html.escape(str(s or ""), quote=True)

ICONS = {
 "lieu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 21s7-5.6 7-11a7 7 0 10-14 0c0 5.4 7 11 7 11z"/><circle cx="12" cy="10" r="2.6"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>',
 "tel":  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 5c0 8 7 15 15 15l0-3.5-4-1.5-2 2a12 12 0 01-6-6l2-2L11 5 7.5 5 4 5z"/></svg>',
}

# ---------- rendu des blocs ----------
def render_emphead(e):
    logo = ('<img class="emp-logo" src="%s" alt="%s" referrerpolicy="no-referrer" '
            'onerror="this.style.display=\'none\'">' % (esc(e["logo"]), esc(e["entreprise"]))) if e.get("logo") else ""
    loc = ('<span class="emp-loc">%s</span>' % esc(e["lieu"])) if e.get("lieu") else ""
    return ('<div class="emp-head"><div class="emp-id"><h3 class="emp-name">%s</h3>%s</div>%s</div>'
            % (esc(e["entreprise"]), loc, logo))

def render_poste(p):
    date = ('<span class="poste-date">%s</span>' % esc(p["date"])) if p.get("date") else ""
    pts = "".join("<li>%s</li>" % esc(x) for x in p.get("points", []))
    pts = ('<ul class="poste-points">%s</ul>' % pts) if pts else ""
    sites = ""
    if p.get("sites"):
        cells = "".join(
            ('<div class="site"><b class="site-abbr">%s</b>'
             '<a class="site-link" href="https://%s" target="_blank" rel="noopener">%s</a></div>'
             % (esc(s["abbr"]), esc(s["url"]), esc(s["url"]))) for s in p["sites"])
        sites = '<div class="sites-grid">%s</div>' % cells
    return ('<article class="poste"><h4 class="poste-title"><span>%s</span>%s</h4>%s%s</article>'
            % (esc(p["titre"]), date, pts, sites))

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
    nt, pt = ("h1","h2") if cover else ("p","p")
    return ('<header class="head %s"><div class="photo-pill"></div>'
            '<img class="photo" src="assets/img/photo.jpg" alt="Photo de %s %s">'
            '<div class="namebox"><%s class="nom">%s</%s><%s class="prenoms">%s</%s></div></header>'
            % (cls, esc(cv["nom"]), esc(cv["prenoms"]), nt, esc(cv["nom"]), nt, pt, esc(cv["prenoms"]), pt))

# ---------- construction ----------
def build():
    with open(DATA, encoding="utf-8") as f:
        cv = json.load(f)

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

    refs_html = ""
    if cv.get("references"):
        refs_html = ('<div class="refs-on-band"><div class="refs-title">RÉFÉRENCES</div>%s</div>'
                     % "".join(render_ref(r) for r in cv["references"]))

    # blocs ordonnés : groupes société (en-tête + postes) puis formations
    blocks = []
    for e in cv.get("employeurs", []):
        blocks.append({"html": render_emphead(e), "keep": True})
        for p in e.get("postes", []):
            blocks.append({"html": render_poste(p), "keep": False})
    if cv.get("formations"):
        blocks.append({"html": title("Formations"), "keep": True})
        for f in cv["formations"]:
            blocks.append({"html": render_formation(f), "keep": False})

    pieces = {
        "header_cover": header(cv, cover=True),
        "header_mini":  header(cv, cover=False),
        "sidebar":      sidebar,
        "refs":         refs_html,
        "profil":       ('<p class="profil">%s</p>' % esc(cv["profil"])) if cv.get("profil") else "",
        "exp_title":    '<h3 class="section-title">Expériences professionnelles</h3>',
        "blocks":       blocks,
    }
    data_json = json.dumps(pieces, ensure_ascii=False).replace("</", "<\\/")

    stamp = datetime.date.today().isoformat()
    ver = datetime.datetime.now().strftime("%Y%m%d%H%M%S")   # anti-cache CSS/JS
    full_name = "%s %s" % (cv["nom"], cv["prenoms"])
    desc = "Curriculum Vitæ de %s — %s." % (full_name, ", ".join(cv.get("competences", []))[:120] or "Développeur & designer")
    kw = ", ".join(cv.get("competences", []) + cv.get("langages", []) + [full_name, "CV", "Bénin", "développeur", "designer"])

    doc = """<!DOCTYPE html>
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
<link rel="icon" href="assets/img/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/img/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="assets/img/favicon-16.png">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="CV Jules T.">
<meta name="application-name" content="CV Jules T.">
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
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="CV — {name}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{url}assets/img/og-image.jpg">
<script type="application/ld+json">
{{
  "@context":"https://schema.org","@type":"Person",
  "name":"{name}","givenName":"{prenoms}","familyName":"{nom}",
  "jobTitle":"Responsable du développement — Développeur logiciel, web & mobile, designer",
  "url":"{url}","image":"{url}assets/img/apple-touch-icon.png",
  "email":"mailto:julesmahounou1@gmail.com",
  "address":{{"@type":"PostalAddress","addressLocality":"Abomey-Calavi","addressCountry":"BJ"}},
  "knowsLanguage":["fr","en","fon"]
}}
</script>
<!-- Généré par build.py le {stamp} — éditer data/cv.json, pas ce fichier -->
<link rel="stylesheet" href="assets/css/style.css?v={ver}">
</head>
<body>
<div class="toolbar">
  <button id="dl-pdf" class="btn" title="Enregistrer au format PDF">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3v12m0 0l-4-4m4 4l4-4"/><path d="M5 21h14"/></svg>
    Télécharger en PDF
  </button>
</div>
<div class="doc" id="doc"></div>
<script id="cv-data" type="application/json">{data}</script>
<script src="assets/js/paginate.js?v={ver}"></script>
<script src="assets/js/download.js?v={ver}"></script>
</body>
</html>
""".format(name=esc(full_name), desc=esc(desc), kw=esc(kw), url=SITE_URL,
           nom=esc(cv["nom"]), prenoms=esc(cv["prenoms"]), stamp=stamp, ver=ver, data=data_json)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(doc)
    print("index.html généré — %d blocs, pagination par mesure (paginate.js)" % len(blocks))

if __name__ == "__main__":
    build()
