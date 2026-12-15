// Pagination par mesure réelle : on empile les blocs dans la page et on
// mesure la hauteur rendue ; dès que ça dépasse le bas de la feuille A4,
// on crée la page suivante. Fini les estimations -> chaque page se remplit
// jusqu'en bas (espacement normal conservé, pas d'étirement).
(function () {
  var P = JSON.parse(document.getElementById('cv-data').textContent);
  var doc = document.getElementById('doc');
  var PAGE_H = 1123;   // A4 @96dpi
  var PAD_B = 40;      // marge basse de sécurité
  var page, main, contCount = 0;

  function add(html, parent) {
    parent.insertAdjacentHTML('beforeend', html);
    return parent.lastElementChild;
  }
  function newPage(kind, bandHtml) {
    page = document.createElement('section');
    page.className = 'page page--' + kind;
    var band = document.createElement('div');
    band.className = 'band';
    if (bandHtml) {
      band.innerHTML = '<div class="band-inner' +
        (kind === 'cover' ? ' band-inner--cover' : '') + '">' + bandHtml + '</div>';
    }
    page.appendChild(band);
    page.insertAdjacentHTML('beforeend', kind === 'cover' ? P.header_cover : P.header_mini);
    main = document.createElement('main');
    main.className = 'maincol';
    page.appendChild(main);
    doc.appendChild(page);
  }
  function fits() {
    return (main.getBoundingClientRect().bottom - page.getBoundingClientRect().top) <= (PAGE_H - PAD_B);
  }

  // Couverture : profil + titre + début du contenu
  newPage('cover', P.sidebar);
  if (P.profil) add(P.profil, main);
  add(P.exp_title, main);

  var blocks = P.blocks;
  for (var i = 0; i < blocks.length; i++) {
    var b = blocks[i];
    var node = add(b.html, main);

    if (!fits()) {                       // déborde -> nouvelle page
      main.removeChild(node);
      newPage('cont', contCount === 0 ? P.refs : '');
      contCount++;
      add(b.html, main);
    } else if (b.keep && i + 1 < blocks.length) {
      // en-tête de société / titre : ne pas le laisser seul en bas de page
      var nxt = add(blocks[i + 1].html, main);
      if (!fits()) {
        main.removeChild(nxt);
        main.removeChild(node);
        newPage('cont', contCount === 0 ? P.refs : '');
        contCount++;
        add(b.html, main);
      } else {
        main.removeChild(nxt);           // annule l'aperçu, la boucle l'ajoutera
      }
    }
  }
})();
