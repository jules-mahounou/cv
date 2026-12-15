# CV — TODJINOU Mahounou Jules

Version web, légère et portable, du CV (fini le PSD de 250 Mo). Le contenu
vit dans un seul fichier de données ; le design est en HTML/CSS ; un bouton
permet de télécharger le tout en PDF.

## Structure

```
cv/
├── index.html            ← page générée (ne pas éditer à la main)
├── build.py              ← régénère index.html à partir des données
├── data/cv.json          ← ✏️  TOUT le contenu du CV est ici
├── assets/
│   ├── css/style.css     ← le design (couleurs, mise en page)
│   ├── js/download.js    ← bouton « Télécharger en PDF »
│   └── img/              ← photo + motif de fond
├── scripts/add_experience.py
└── .github/workflows/    ← automatisations GitHub
```

## Modifier le CV

1. Édite **`data/cv.json`** (texte, expériences, formations, références…).
2. Régénère la page :
   ```bash
   python build.py
   ```
3. Ouvre `index.html` dans ton navigateur.

> La répartition sur les pages A4 est automatique : ajoute ou retire des
> expériences, `build.py` recalcule les pages tout seul.

## Télécharger en PDF

Ouvre la page → bouton **« Télécharger en PDF »** (en bas à droite) →
dans la fenêtre d'impression, choisis **« Enregistrer au format PDF »**,
marges **Aucune**, et coche **Graphiques d'arrière-plan**. Rendu fidèle au
pixel (texte net, format A4).

## Ajouter une expérience sans toucher au code

Onglet **Actions** du dépôt → **« ➕ Ajouter une expérience »** →
**Run workflow**. Remplis le formulaire (titre, entreprise, date, puces…),
choisis en haut/en bas, et valide. Le workflow met à jour `data/cv.json`,
régénère `index.html` et pousse le commit.

👉 Choisis la **branche** avant de lancer :
- branche **`test`** → la modif part sur la page de test ;
- branche **`main`** → la modif part directement en prod.

## Pages test & prod

Deux adresses alimentées automatiquement :

| Environnement | Branche | URL |
|---------------|---------|-----|
| **Prod**      | `main`  | `https://jules-mahounou.github.io/cv/` |
| **Test**      | `test`  | `https://jules-mahounou.github.io/cv/test/` |

Chaque `push` sur `main` déploie la prod ; chaque `push` sur `test` déploie
la page de test. Flux conseillé : on teste sur `test`, puis on fusionne
`test` → `main` quand c'est bon.

### Activer GitHub Pages (à faire une seule fois)

1. Pousse ce dépôt, crée la branche `test` (`git switch -c test && git push -u origin test`).
2. Laisse tourner les workflows une première fois (ils créent la branche `gh-pages`).
3. **Settings → Pages → Build and deployment → Source : _Deploy from a branch_**,
   branche **`gh-pages`**, dossier **`/ (root)`**, puis **Save**.

## Remettre un contenu à jour

- Corriger une info : édite `data/cv.json`, `python build.py`, commit.
- Changer la photo : remplace `assets/img/photo.jpg` (même nom).
- Changer les couleurs : variables en haut de `assets/css/style.css`.

## Lettres (motivation / recommandation)

Bibliothèque de lettres à la charte du CV, dans `lettres/`.

1. Crée un fichier `lettres/ma-lettre.json` (copie `exemple-motivation.json`).
   Champs : `objet`, `lieu`, `date` (vide = date du jour), `destinataire` (liste),
   `appel`, `corps`, `politesse`, `signataire`, `signataire_titre`.
2. Dans le `corps`, formatage simple : `**gras**`, `__italique__`, ligne vide =
   nouveau paragraphe, lignes `- …` = liste à puces.
3. `python build_lettre.py` → une page par lettre + `lettres/index.html`.

En ligne : `https://jules-mahounou.github.io/cv/lettres/` (index) et
`…/cv/lettres/ma-lettre.html` (chaque lettre, avec bouton PDF).

## Archives PDF

À chaque changement de contenu, le workflow **« Archiver les PDF »** régénère les
PDF (CV + chaque lettre) avec les logos chargés et les range dans `archives/` :

```
archives/cv/CV_TODJINOU_Mahounou_Jules.pdf
archives/lettres/Lettre_<nom>.pdf
```

Seule la dernière version de chaque PDF est conservée (dossier propre, toujours à
jour). Pour un historique daté, modifier le nom de sortie dans `scripts/archive.py`.
