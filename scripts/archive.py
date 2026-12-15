#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
archive.py — rend le CV et chaque lettre en PDF et les range dans archives/.

Prévu pour tourner en CI (GitHub Actions), où le navigateur a accès à
Internet : les logos des sociétés se chargent donc correctement.

  python scripts/archive.py

Produit :
  archives/cv/CV_TODJINOU_Mahounou_Jules.pdf
  archives/lettres/Lettre_<nom>.pdf   (une par lettre)
"""
import pathlib, glob
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARGIN = {"top": "0", "bottom": "0", "left": "0", "right": "0"}

def targets():
    out = [(ROOT / "index.html", ROOT / "archives/cv/CV_TODJINOU_Mahounou_Jules.pdf")]
    for h in sorted(glob.glob(str(ROOT / "lettres" / "*.html"))):
        p = pathlib.Path(h)
        if p.stem == "index":
            continue
        out.append((p, ROOT / ("archives/lettres/Lettre_%s.pdf" % p.stem)))
    return out

def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for src, out in targets():
            out.parent.mkdir(parents=True, exist_ok=True)
            page = browser.new_page()
            # DOM prêt suffit : la pagination (paginate.js) s'exécute aussitôt,
            # sans attendre l'événement "load". On ne bloque donc pas sur un
            # logo externe lent — s'il n'arrive pas, onerror le masque.
            try:
                page.goto(src.as_uri(), wait_until="domcontentloaded", timeout=60000)
            except Exception:
                pass
            try:
                page.wait_for_load_state("networkidle", timeout=8000)  # laisse les logos finir si possible
            except Exception:
                pass
            page.wait_for_timeout(1500)          # marge pour la mise en page + images
            page.emulate_media(media="print")
            page.pdf(path=str(out), format="A4", print_background=True, margin=MARGIN)
            page.close()
            print("archivé :", out.relative_to(ROOT))
        browser.close()

if __name__ == "__main__":
    main()
