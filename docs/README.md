# Documentation d'Algo

Algo exécute les algorithmes écrits dans la syntaxe enseignée au lycée en Tunisie.

- [Le langage](langage.md) : variables, conditions, boucles, fonctions, tableaux, enregistrements, fichiers
- [Les fonctions prédéfinies](fonctions.md) : `Écrire`, `Lire`, `Long`, `Aléa`…
- [Algorithmes classiques](algorithmes.md) : tris, recherche dichotomique, PGCD, conversions…
- [Exercices du bac](exercices.md) : vingt exercices d'examen avec leurs corrections
- [Comprendre une erreur](langage.md#comprendre-une-erreur)
- [Limites connues](langage.md#limites-connues) : ce qu'Algo ne sait pas encore faire

## Installation

[Le site](https://rayenmnif.github.io/algo/web/) permet d'écrire et d'exécuter un programme sans rien installer.

Pour utiliser Algo sur votre ordinateur, il faut [Python](https://www.python.org/downloads/) 3.11 ou plus récent. Dans un terminal :

```
pip install git+https://github.com/RayenMnif/algo
```

N'utilisez pas `pip install algo` : ce nom appartient à un autre projet.

## Premier programme

Créez un fichier `bonjour.algo` :

```algo
nom ← Lire("Votre nom : ")
Écrire("Bonjour ", nom, " !")
```

Puis lancez-le :

```
algo bonjour.algo
```

La commande `algo` sans fichier ouvre un mode interactif : chaque ligne est exécutée dès que vous
appuyez sur Entrée. Tapez `quit` pour en sortir.

## Partager un programme

Sur le site, le bouton « Partager » (trois points reliés) copie un lien qui contient le programme et ses entrées. Celui qui
l'ouvre voit le programme et peut le lancer ou le modifier de son côté.

Pour montrer un programme dans un cours en ligne ou un blog, mettez ce lien dans un cadre. Les élèves le lancent sans quitter
votre page :

```html
<iframe src="le lien copié" width="100%" height="600" title="Algo"></iframe>
```
