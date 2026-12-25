# Les fonctions prédéfinies

## Entrées et sorties

| Appel | Effet |
|---|---|
| `Écrire(a, b, …)` | affiche les valeurs à la suite, sans espace entre elles, puis passe à la ligne |
| `Écrire_nl(a, b, …)` | comme `Écrire`, puis saute une ligne de plus |
| `Lire(x)`, `Lire(T[i])`, `Lire(M[i, j])` | attend une ligne tapée au clavier et la range dans la variable ou la case |
| `x ← Lire("message")` | affiche le message, puis attend une ligne et la renvoie |

Avec un [fichier](langage.md#fichiers) `F` :

| Appel | Effet |
|---|---|
| `Ouvrir("Notes.txt", F, "r")` | ouvre le fichier dans le mode indiqué |
| `Fermer(F)` | ferme le fichier |
| `Fin_fichier(F)` | `vrai` s'il n'y a plus rien à lire |
| `Écrire(F, a, b, …)` | fichier texte : écrit les valeurs à la suite, sans passer à la ligne ; fichier de données : ajoute les valeurs |
| `Écrire_nl(F, a, b, …)` | fichier texte : écrit les valeurs, puis passe à la ligne |
| `Lire_ligne(F, ch)` | fichier texte : lit la ligne suivante |
| `Lire(F, x)` | fichier de données : lit la valeur suivante ; fichier texte : lit tout le reste |

`Lire(x)` range un nombre si la ligne tapée est un nombre, et une chaîne sinon. Si `x` est déclarée
`Chaîne`, elle reste une chaîne :

```algo
Lire(n)
Écrire("Le double est ", n * 2)
```

`Lire("message")` renvoie toujours une chaîne. Pour calculer, convertissez-la avec `Valeur`.

## Nombres

| Appel | Résultat | Exemple | Donne |
|---|---|---|---|
| `Abs(x)` | valeur absolue | `Abs(-5)` | `5` |
| `Ent(x)` | partie entière (les décimales sont supprimées) | `Ent(4.7)` | `4` |
| `Arrondi(x)` | entier le plus proche | `Arrondi(4.7)` | `5` |
| `RacineCarré(x)`, `Racine_carrée(x)` | racine carrée, toujours réelle | `RacineCarré(16)` | `4.0` |
| `Ln(x)` | logarithme népérien | `Ln(1)` | `0.0` |
| `Aléa(a, b)` | entier au hasard entre `a` et `b` compris | `Aléa(1, 6)` | de `1` à `6` |

Quand `x` est exactement au milieu, `Arrondi` choisit l'entier pair : `Arrondi(2.5)` donne `2` et
`Arrondi(3.5)` donne `4`.

## Chaînes

Le premier caractère porte le numéro 0.

| Appel | Résultat | Exemple | Donne |
|---|---|---|---|
| `Long(ch)` | nombre de caractères | `Long("Hello")` | `5` |
| `Majus(ch)` | chaîne en majuscules | `Majus("algo")` | `ALGO` |
| `Pos(ch1, ch2)` | position de `ch1` dans `ch2`, ou `-1` | `Pos("lo", "Hello")` | `3` |
| `Sous_chaine(ch, d, f)` | caractères de `d` à `f - 1` | `Sous_chaine("Hello", 0, 2)` | `He` |
| `Effacer(ch, d, f)` | `ch` sans les caractères de `d` à `f - 1` | `Effacer("Hello", 0, 2)` | `llo` |

Pour `Sous_chaine` et `Effacer`, il faut `0 ≤ d ≤ f`. Si `f` dépasse `Long(ch)`, ils s'arrêtent à la fin de
la chaîne. `Effacer` et `Majus` ne changent pas la chaîne de départ : ils en renvoient une nouvelle.

## Conversions

| Appel | Résultat | Exemple | Donne |
|---|---|---|---|
| `Ord(c)` | code du caractère | `Ord("A")` | `65` |
| `Chr(n)` | caractère qui a le code `n` | `Chr(66)` | `B` |
| `Convch(x)` | le nombre sous forme de chaîne | `Convch(12)` | `12` |
| `Valeur(ch)` | la chaîne sous forme de nombre | `Valeur("3.5")` | `3.5` |
| `Estnum(ch)` | `vrai` si `Valeur(ch)` est possible | `Estnum("abc")` | `faux` |
