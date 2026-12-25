# Algorithmes classiques

Les algorithmes étudiés en section Sciences de l'informatique, écrits comme au lycée tunisien. Chaque
programme est complet : lancez-le, changez les valeurs et regardez ce qui se passe. Les tris affichent le tableau
après chaque étape, comme dans une exécution à la main.

Les cases sont numérotées à partir de 0. Pour vous entraîner ensuite sur de vrais sujets, il y a les
[exercices du bac](exercices.md).

| Algorithme | Idée |
|---|---|
| [Tri par sélection](#tri-par-sélection) | placer le plus petit, puis recommencer |
| [Tri à bulles](#tri-à-bulles) | permuter les voisins mal rangés |
| [Tri par insertion](#tri-par-insertion) | insérer chaque case parmi les précédentes |
| [Tri Shell](#tri-shell) | trier par insertion avec un pas qui diminue |
| [Recherche dichotomique](#recherche-dichotomique) | couper en deux un tableau trié |
| [PGCD et PPCM](#pgcd-et-ppcm) | remplacer (a, b) par (b, a Mod b) |
| [Nombres premiers](#nombres-premiers) | essayer les diviseurs jusqu'à la racine carrée |
| [Conversion entre bases](#conversion-entre-bases) | divisions successives, puis multiplications |
| [Combinaisons et arrangements](#combinaisons-et-arrangements) | un produit plutôt que trois factorielles |
| [Résoudre f(x) = 0](#résoudre-fx--0) | couper en deux un intervalle où f change de signe |
| [Point fixe](#point-fixe) | répéter x ← f(x) |
| [Aire sous une courbe](#aire-sous-une-courbe) | additionner des rectangles ou des trapèzes |

## Tri par sélection

Le tri par sélection cherche le plus petit élément de la partie non triée, puis l'échange avec la première case
de cette partie. Après chaque tour, une case de plus est à sa place définitive.

On retient la **position** du minimum, pas sa valeur : il faut savoir quelle case échanger. La boucle s'arrête à
`n - 2`, car la dernière case est forcément à sa place quand toutes les autres le sont.

```algo
Tab = Tableau de 100 Entier

Procédure Tri_selection(@T : Tab, n : Entier)
i, j, min, temp : Entier
Début
    Pour i de 0 à n - 2 Faire
        min ← i
        Pour j de i + 1 à n - 1 Faire
            Si T[j] < T[min] Alors
                min ← j
            Fin Si
        Fin Pour
        temp ← T[i]
        T[i] ← T[min]
        T[min] ← temp
        Afficher(T, n)
    Fin Pour
Fin

Procédure Afficher(T : Tab, n : Entier)
ch : Chaîne
i : Entier
Début
    ch ← ""
    Pour i de 0 à n - 1 Faire
        ch ← ch + Convch(T[i]) + " "
    Fin Pour
    Écrire(ch)
Fin

Algorithme Selection
T : Tab
Début
    T[0] ← 7  T[1] ← 4  T[2] ← 9  T[3] ← 1  T[4] ← 5
    Tri_selection(T, 5)
Fin
```

```text
1 4 9 7 5 
1 4 9 7 5 
1 4 5 7 9 
1 4 5 7 9 
```

Le nombre de comparaisons est toujours `n * (n - 1) / 2`, même si le tableau est déjà trié. En échange, il y a au
plus `n - 1` permutations.

## Tri à bulles

Le tri à bulles compare chaque case à sa voisine et les permute si elles sont mal rangées. À la fin du premier
parcours, le plus grand élément est arrivé dans la dernière case.

On recommence jusqu'à ce qu'un parcours ne permute rien : le tableau est alors trié. Le booléen `permute` évite de
continuer pour rien, et `n ← n - 1` évite de relire les cases déjà à leur place.

```algo
Tab = Tableau de 100 Entier

Procédure Tri_bulles(@T : Tab, n : Entier)
i, temp, taille : Entier
permute : Booléen
Début
    taille ← n
    Répéter
        permute ← faux
        Pour i de 0 à n - 2 Faire
            Si T[i] > T[i + 1] Alors
                temp ← T[i]
                T[i] ← T[i + 1]
                T[i + 1] ← temp
                permute ← vrai
            Fin Si
        Fin Pour
        n ← n - 1
        Afficher(T, taille)
    Jusqu'à Non permute
Fin

Procédure Afficher(T : Tab, n : Entier)
ch : Chaîne
i : Entier
Début
    ch ← ""
    Pour i de 0 à n - 1 Faire
        ch ← ch + Convch(T[i]) + " "
    Fin Pour
    Écrire(ch)
Fin

Algorithme Bulles
T : Tab
Début
    T[0] ← 7  T[1] ← 4  T[2] ← 9  T[3] ← 1  T[4] ← 5
    Tri_bulles(T, 5)
Fin
```

```text
4 7 1 5 9 
4 1 5 7 9 
1 4 5 7 9 
1 4 5 7 9 
```

Le dernier parcours n'a rien changé, et c'est lui qui prouve que le tableau est trié. Pour un tableau déjà trié,
un seul parcours suffit. Le même tri sert à ranger des enregistrements dans
[Trier des rendez-vous](exercices.md#1-trier-des-rendez-vous).

## Tri par insertion

Le tri par insertion prend les cases une par une et insère chacune à sa place parmi les précédentes, déjà triées,
comme on range des cartes dans sa main.

On garde la valeur à insérer dans `x`, puis on décale vers la droite toutes les cases plus grandes. L'ordre des
deux conditions compte : il faut tester `j > 0` **avant** `T[j - 1] > x`, sinon on lit la case -1, qui n'existe pas.

```algo
Tab = Tableau de 100 Entier

Procédure Tri_insertion(@T : Tab, n : Entier)
i, j, x : Entier
Début
    Pour i de 1 à n - 1 Faire
        x ← T[i]
        j ← i
        Tant que j > 0 Et T[j - 1] > x Faire
            T[j] ← T[j - 1]
            j ← j - 1
        Fin Tant que
        T[j] ← x
        Afficher(T, n)
    Fin Pour
Fin

Procédure Afficher(T : Tab, n : Entier)
ch : Chaîne
i : Entier
Début
    ch ← ""
    Pour i de 0 à n - 1 Faire
        ch ← ch + Convch(T[i]) + " "
    Fin Pour
    Écrire(ch)
Fin

Algorithme Insertion
T : Tab
Début
    T[0] ← 7  T[1] ← 4  T[2] ← 9  T[3] ← 1  T[4] ← 5
    Tri_insertion(T, 5)
Fin
```

```text
4 7 9 1 5 
4 7 9 1 5 
1 4 7 9 5 
1 4 5 7 9 
```

Ce tri est très rapide quand le tableau est presque trié. On peut aussi chercher la place de `x` par dichotomie :
c'est l'exercice [Tri par insertion dichotomique](exercices.md#8-tri-par-insertion-dichotomique).

## Tri Shell

Le tri Shell améliore le tri par insertion : il compare d'abord des cases éloignées de `p` positions, puis diminue
le pas `p` jusqu'à 1. Les petites valeurs traversent ainsi vite le tableau.

Le premier pas est le plus grand terme inférieur à `n` de la suite 1, 4, 13, 40… (`p ← 3 * p + 1`). On revient
au terme précédent avec `p Div 3`. Le corps de la boucle est le tri par insertion, où 1 est remplacé par `p`.

```algo
Tab = Tableau de 100 Entier

Procédure Tri_shell(@T : Tab, n : Entier)
p, i, j, x : Entier
Début
    p ← 1
    Tant que 3 * p + 1 < n Faire
        p ← 3 * p + 1
    Fin Tant que

    Tant que p ≥ 1 Faire
        Pour i de p à n - 1 Faire
            x ← T[i]
            j ← i
            Tant que j ≥ p Et T[j - p] > x Faire
                T[j] ← T[j - p]
                j ← j - p
            Fin Tant que
            T[j] ← x
        Fin Pour
        Écrire("Pas ", p, " : ", Contenu(T, n))
        p ← p Div 3
    Fin Tant que
Fin

Fonction Contenu(T : Tab, n : Entier) : Chaîne
ch : Chaîne
i : Entier
Début
    ch ← ""
    Pour i de 0 à n - 1 Faire
        ch ← ch + Convch(T[i]) + " "
    Fin Pour
    Retourner ch
Fin

Algorithme Shell
T : Tab
Début
    T[0] ← 7  T[1] ← 4  T[2] ← 9  T[3] ← 1  T[4] ← 5  T[5] ← 8  T[6] ← 2  T[7] ← 3
    Tri_shell(T, 8)
Fin
```

```text
Pas 4 : 5 4 2 1 7 8 9 3 
Pas 1 : 1 2 3 4 5 7 8 9 
```

Après le pas 4, le tableau n'est pas trié, mais chaque valeur s'est rapprochée de sa place. Le dernier passage,
avec un pas de 1, est un tri par insertion ordinaire : c'est lui qui garantit le résultat.

## Recherche dichotomique

La recherche dichotomique cherche une valeur dans un tableau **trié** : elle la compare à la case du milieu, puis
ne garde que la moitié qui peut la contenir.

Les bornes deviennent `mil - 1` ou `mil + 1`, jamais `mil` : la case du milieu est déjà examinée, et la garder peut
créer une boucle infinie. Si `g` dépasse `d`, il ne reste rien et la valeur est absente.

```algo
Tab = Tableau de 100 Entier

Fonction Rech_dich(T : Tab, n : Entier, x : Entier) : Entier
g, d, mil : Entier
Début
    g ← 0
    d ← n - 1
    Tant que g ≤ d Faire
        mil ← (g + d) Div 2
        Écrire("  entre ", g, " et ", d, " : T[", mil, "] = ", T[mil])
        Si T[mil] = x Alors
            Retourner mil
        Sinon Si T[mil] < x Alors
            g ← mil + 1
        Sinon
            d ← mil - 1
        Fin Si
    Fin Tant que
    Retourner -1
Fin

Algorithme Dichotomie_tableau
T : Tab
i : Entier
Début
    Pour i de 0 à 14 Faire
        T[i] ← 3 * i
    Fin Pour
    Écrire("Position de 27 : ", Rech_dich(T, 15, 27))
    Écrire("Position de 28 : ", Rech_dich(T, 15, 28))
Fin
```

```text
  entre 0 et 14 : T[7] = 21
  entre 8 et 14 : T[11] = 33
  entre 8 et 10 : T[9] = 27
Position de 27 : 9
  entre 0 et 14 : T[7] = 21
  entre 8 et 14 : T[11] = 33
  entre 8 et 10 : T[9] = 27
  entre 10 et 10 : T[10] = 30
Position de 28 : -1
```

Quinze cases demandent au plus 4 comparaisons, et un million de cases, 20. La recherche séquentielle, qui lit les
cases une par une, reste la seule possible si le tableau n'est pas trié. Pour aller plus loin :
[Recherche trichotomique](exercices.md#7-recherche-trichotomique).

## PGCD et PPCM

Le PGCD de deux entiers se calcule avec l'algorithme d'Euclide : tant que `b` n'est pas nul, on remplace le couple
(a, b) par (b, a Mod b). Le dernier `a` est le PGCD.

La version récursive dit la même chose en une ligne. Le PPCM s'en déduit : `PPCM(a, b) = a * b / PGCD(a, b)`. En
divisant avant de multiplier, on manipule des nombres plus petits.

```algo
Fonction PGCD(a : Entier, b : Entier) : Entier
r : Entier
Début
    Tant que b ≠ 0 Faire
        r ← a Mod b
        a ← b
        b ← r
    Fin Tant que
    Retourner a
Fin

Fonction PGCD_rec(a : Entier, b : Entier) : Entier
Début
    Si b = 0 Alors
        Retourner a
    Fin Si
    Retourner PGCD_rec(b, a Mod b)
Fin

Fonction PPCM(a : Entier, b : Entier) : Entier
Début
    Retourner a Div PGCD(a, b) * b
Fin

Algorithme Diviseurs_communs
Début
    Écrire("PGCD(84, 36) = ", PGCD(84, 36))
    Écrire("PGCD_rec(36, 84) = ", PGCD_rec(36, 84))
    Écrire("PPCM(84, 36) = ", PPCM(84, 36))
Fin
```

```text
PGCD(84, 36) = 12
PGCD_rec(36, 84) = 12
PPCM(84, 36) = 252
```

Il n'est pas nécessaire que `a` soit le plus grand : si `a < b`, le premier tour échange les deux nombres. La
méthode par soustractions (`a ← a - b` ou `b ← b - a`) donne le même résultat, souvent avec beaucoup plus de tours.

## Nombres premiers

Un entier est premier s'il a exactement deux diviseurs, 1 et lui-même. Pour le vérifier, il suffit d'essayer les
diviseurs `d` tels que `d * d ≤ n`.

En effet, si `n = d * q`, l'un des deux ne dépasse pas la racine carrée de `n`. N'oubliez pas que 0 et 1 ne sont pas
premiers. La même idée donne la décomposition en facteurs premiers : on divise par 2 autant que possible, puis
par 3, etc. Ce qui reste à la fin est le dernier facteur.

```algo
Fonction Premier(n : Entier) : Booléen
d : Entier
Début
    d ← 2
    Tant que d * d ≤ n Et n Mod d ≠ 0 Faire
        d ← d + 1
    Fin Tant que
    Retourner n > 1 Et d * d > n
Fin

Fonction Facteurs(n : Entier) : Chaîne
d : Entier
res : Chaîne
Début
    res ← ""
    d ← 2
    Tant que d * d ≤ n Faire
        Si n Mod d = 0 Alors
            res ← res + Convch(d) + " * "
            n ← n Div d
        Sinon
            d ← d + 1
        Fin Si
    Fin Tant que
    Retourner res + Convch(n)
Fin

Algorithme Arithmetique
i : Entier
ch : Chaîne
Début
    ch ← ""
    Pour i de 0 à 30 Faire
        Si Premier(i) Alors
            ch ← ch + Convch(i) + " "
        Fin Si
    Fin Pour
    Écrire(ch)
    Écrire("360 = ", Facteurs(360))
    Écrire("2026 = ", Facteurs(2026))
Fin
```

```text
2 3 5 7 11 13 17 19 23 29 
360 = 2 * 2 * 2 * 3 * 3 * 5
2026 = 2 * 1013
```

Il est inutile de vérifier que chaque facteur trouvé est premier : quand on arrive à `d`, on a déjà divisé `n` par tous
les nombres plus petits.

## Conversion entre bases

Pour passer de la base 10 à une base `b`, on divise par `b` jusqu'à obtenir 0 : les restes, lus du dernier au premier,
sont les chiffres du nombre.

Dans l'autre sens, on lit les chiffres de gauche à droite : à chaque fois, on multiplie le résultat par `b` et on
ajoute le chiffre. Une chaîne contenant tous les chiffres sert dans les deux sens : `chiffres[r]` donne le chiffre de
valeur `r`, et `Pos` donne la valeur d'un chiffre. Pour passer d'une base à une autre, on passe par la base 10.

```algo
Fonction Vers_base(n : Entier, b : Entier) : Chaîne
chiffres, res : Chaîne
Début
    chiffres ← "0123456789ABCDEF"
    res ← ""
    Répéter
        res ← chiffres[n Mod b] + res
        n ← n Div b
    Jusqu'à n = 0
    Retourner res
Fin

Fonction Vers_decimal(ch : Chaîne, b : Entier) : Entier
i, res : Entier
Début
    res ← 0
    Pour i de 0 à Long(ch) - 1 Faire
        res ← res * b + Pos(ch[i], "0123456789ABCDEF")
    Fin Pour
    Retourner res
Fin

Algorithme Bases
Début
    Écrire("202 en base 2 : ", Vers_base(202, 2))
    Écrire("202 en base 16 : ", Vers_base(202, 16))
    Écrire("CA (base 16) en base 10 : ", Vers_decimal("CA", 16))
    Écrire("312 (base 8) en base 2 : ", Vers_base(Vers_decimal("312", 8), 2))
Fin
```

```text
202 en base 2 : 11001010
202 en base 16 : CA
CA (base 16) en base 10 : 202
312 (base 8) en base 2 : 11001010
```

`Répéter` est préférable à `Tant que` ici : avec `Tant que n > 0`, le nombre 0 donnerait une chaîne vide. Entre les
bases 2, 8 et 16, il existe un raccourci sans passer par la base 10 :
[D'octal en binaire](exercices.md#2-doctal-en-binaire).

## Combinaisons et arrangements

C(n, p) est le nombre de façons de choisir `p` objets parmi `n`, sans tenir compte de l'ordre. A(n, p) compte les
choix où l'ordre est important.

Les formules sont `A(n, p) = n! / (n - p)!` et `C(n, p) = A(n, p) / p!`. Calculer les trois factorielles donne des
nombres énormes, qui dépassent vite la taille d'un entier dans beaucoup de langages. Or `n! / (n - p)!` est
simplement le produit `n * (n - 1) * … * (n - p + 1)`. La fonction récursive utilise le triangle de Pascal :
`C(n, p) = C(n - 1, p - 1) + C(n - 1, p)`.

```algo
Fonction Arrangement(n : Entier, p : Entier) : Entier
i, res : Entier
Début
    res ← 1
    Pour i de n - p + 1 à n Faire
        res ← res * i
    Fin Pour
    Retourner res
Fin

Fonction Combinaison(n : Entier, p : Entier) : Entier
Début
    Retourner Arrangement(n, p) Div Arrangement(p, p)
Fin

Fonction Pascal(n : Entier, p : Entier) : Entier
Début
    Si p = 0 Ou p = n Alors
        Retourner 1
    Fin Si
    Retourner Pascal(n - 1, p - 1) + Pascal(n - 1, p)
Fin

Algorithme Denombrement
Début
    Écrire("A(5, 2) = ", Arrangement(5, 2))
    Écrire("C(5, 2) = ", Combinaison(5, 2))
    Écrire("C(5, 2) avec Pascal = ", Pascal(5, 2))
    Écrire("C(49, 6) = ", Combinaison(49, 6))
Fin
```

```text
A(5, 2) = 20
C(5, 2) = 10
C(5, 2) avec Pascal = 10
C(49, 6) = 13983816
```

`Arrangement(p, p)` est la factorielle de `p`. N'essayez pas `Pascal(49, 6)` : la fonction recalcule sans cesse les
mêmes valeurs, et il lui faudrait des millions d'appels.

## Résoudre f(x) = 0

Pour trouver une valeur approchée d'une solution de f(x) = 0, on part d'un intervalle [a, b] où f est continue et
change de signe, puis on le coupe en deux jusqu'à la précision voulue.

Si `f(a)` et `f(m)` sont de signes contraires, leur produit est négatif et la solution est entre `a` et `m`. Sinon,
elle est entre `m` et `b`. Ici, on résout x³ + x - 1 = 0 sur [0, 1].

```algo
Fonction f(x : Réel) : Réel
Début
    Retourner x ^ 3 + x - 1
Fin

Fonction Zero(a : Réel, b : Réel, eps : Réel) : Réel
m : Réel
Début
    Tant que b - a > eps Faire
        m ← (a + b) / 2
        Si f(a) * f(m) ≤ 0 Alors
            b ← m
        Sinon
            a ← m
        Fin Si
    Fin Tant que
    Retourner (a + b) / 2
Fin

Algorithme Equation
x : Réel
Début
    x ← Zero(0, 1, 0.000001)
    Écrire("x = ", Arrondi(x * 10000) / 10000)
    Écrire("f(x) est presque nul : ", Abs(f(x)) < 0.00001)
Fin
```

```text
x = 0.6823
f(x) est presque nul : vrai
```

Ne testez pas `f(m) = 0` pour arrêter la boucle : avec des réels, l'égalité exacte n'arrive presque jamais. On
compare la largeur de l'intervalle à la précision `eps`.

## Point fixe

Un point fixe de f est une valeur x telle que f(x) = x. Pour l'approcher, on part d'une valeur quelconque et on répète
x ← f(x) jusqu'à ce que deux valeurs successives soient presque égales.

Cet algorithme récurrent garde deux termes : l'ancien et le nouveau. Le point fixe de f(x) = √(1 + x) est le nombre
d'or, environ 1.618.

```algo
Fonction f(x : Réel) : Réel
Début
    Retourner Racine_carré(1 + x)
Fin

Algorithme Point_fixe
x, ancien : Réel
tours : Entier
Début
    x ← 1
    tours ← 0
    Répéter
        ancien ← x
        x ← f(ancien)
        tours ← tours + 1
    Jusqu'à Abs(x - ancien) < 0.00001
    Écrire("Point fixe : ", Arrondi(x * 10000) / 10000)
    Écrire("Trouvé en ", tours, " tours")
Fin
```

```text
Point fixe : 1.618
Trouvé en 11 tours
```

La méthode ne marche pas avec toutes les fonctions : avec f(x) = 2x + 1, les valeurs s'éloignent au lieu de se
rapprocher, et la boucle ne s'arrête jamais.

## Aire sous une courbe

L'aire entre une courbe et l'axe des abscisses, sur [a, b], s'obtient en découpant l'intervalle en `n` bandes de
largeur `h = (b - a) / n`, puis en additionnant leurs aires.

La méthode des rectangles prend la hauteur au milieu de chaque bande. La méthode des trapèzes prend la moyenne des
hauteurs des deux bords. L'aire exacte sous f(x) = x² entre 0 et 3 est 9.

```algo
Fonction f(x : Réel) : Réel
Début
    Retourner x * x
Fin

Fonction Rectangles(a : Réel, b : Réel, n : Entier) : Réel
h, S : Réel
i : Entier
Début
    h ← (b - a) / n
    S ← 0
    Pour i de 0 à n - 1 Faire
        S ← S + f(a + (i + 0.5) * h)
    Fin Pour
    Retourner S * h
Fin

Fonction Trapezes(a : Réel, b : Réel, n : Entier) : Réel
h, S : Réel
i : Entier
Début
    h ← (b - a) / n
    S ← (f(a) + f(b)) / 2
    Pour i de 1 à n - 1 Faire
        S ← S + f(a + i * h)
    Fin Pour
    Retourner S * h
Fin

Algorithme Aires
Début
    Écrire("Rectangles, n = 10 : ", Arrondi(Rectangles(0, 3, 10) * 10000) / 10000)
    Écrire("Trapèzes, n = 10 : ", Arrondi(Trapezes(0, 3, 10) * 10000) / 10000)
    Écrire("Rectangles, n = 1000 : ", Arrondi(Rectangles(0, 3, 1000) * 10000) / 10000)
Fin
```

```text
Rectangles, n = 10 : 8.9775
Trapèzes, n = 10 : 9.045
Rectangles, n = 1000 : 9.0
```

On calcule `a + i * h` à chaque tour au lieu d'ajouter `h` à `x` : les petites erreurs d'arrondi ne s'accumulent pas. Et
on multiplie par `h` une seule fois, à la fin.
