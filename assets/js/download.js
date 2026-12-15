// Télécharger le CV en PDF : on ouvre la boîte d'impression du navigateur,
// où l'on choisit « Enregistrer au format PDF ». C'est la méthode qui garde
// le design au pixel près (texte net, vectoriel) sur du A4.
document.addEventListener('DOMContentLoaded', function () {
  var btn = document.getElementById('dl-pdf');
  if (btn) btn.addEventListener('click', function () { window.print(); });
});
