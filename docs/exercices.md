# Exercices du bac

Vingt exercices tirés des épreuves d'algorithmique et programmation du baccalauréat tunisien,
section Sciences de l'informatique. Cherchez d'abord sur papier, puis dans
l'[éditeur](https://rayenmnif.github.io/algo/web/), et n'ouvrez la correction qu'à la fin.

Les énoncés sont résumés : le lien « sujet » mène au texte officiel, sur le site du ministère. Les cases
et les caractères sont numérotés à partir de 0, même quand le sujet d'origine commence à 1. Les corrections
ne sont pas les corrigés officiels : une autre solution peut être juste. Au bac, ajoutez les tableaux
de déclaration des types et des objets.

| Exercice | À travailler |
|---|---|
| [1. Trier des rendez-vous](#1-trier-des-rendez-vous) | enregistrements, tri |
| [2. D'octal en binaire](#2-doctal-en-binaire) | bases, tableau de chaînes |
| [3. Quatre cases alignées](#3-quatre-cases-alignées) | matrice, compteurs |
| [4. Séquences de somme nulle](#4-séquences-de-somme-nulle) | matrice, trois boucles, fichier texte |
| [5. Points cols](#5-points-cols) | matrice, minimum et maximum |
| [6. Tours de Hanoï](#6-tours-de-hanoï) | récursivité, fichier d'enregistrements |
| [7. Recherche trichotomique](#7-recherche-trichotomique) | récursivité |
| [8. Tri par insertion dichotomique](#8-tri-par-insertion-dichotomique) | tri, recherche dichotomique |
| [9. Exponentielle rapide](#9-exponentielle-rapide) | récursivité, somme d'une série |
| [10. Matrice stochastique](#10-matrice-stochastique) | réels, produit d'un tableau et d'une matrice |
| [11. Nombres triangulaires carrés](#11-nombres-triangulaires-carrés) | arithmétique, tableau d'enregistrements |
| [12. Lignes et colonnes symétriques](#12-lignes-et-colonnes-symétriques) | matrice de lettres, palindromes, fichier texte |
| [13. Vérifier des RIB](#13-vérifier-des-rib) | très grands nombres, tri d'un fichier |
| [14. Suite de Thue-Morse](#14-suite-de-thue-morse) | récurrence, binaire |
| [15. Nombres brésiliens](#15-nombres-brésiliens) | bases, fichier d'enregistrements |
| [16. Nettoyer un texte](#16-nettoyer-un-texte) | chaînes, fichiers texte |
| [17. Codage de Fibonacci](#17-codage-de-fibonacci) | récurrence, chaînes |
| [18. Multiplication d'Ibn Al Banna](#18-multiplication-dibn-al-banna) | diagonales d'une matrice, retenues |
| [19. Chiffrement par OU exclusif](#19-chiffrement-par-ou-exclusif) | binaire, chaînes, fichiers |
| [20. Chiffrement par mot-clé](#20-chiffrement-par-mot-clé) | matrices, tri de colonnes |

## 1. Trier des rendez-vous

Bac 2021, session de contrôle, exercice 2 (3 points) :
[sujet](http://www.bacweb.tn/bac/2021/controle/informatique/algorithme.pdf)

Un rendez-vous est un enregistrement de trois champs : le jour `NJ`, le mois `NM` et la description `Desc`.
Déclarez les types nécessaires, puis écrivez la procédure `Tri_RDV(@T, N)` qui trie les `N` rendez-vous du
tableau `T` par mois croissant. Deux rendez-vous du même mois sont triés par jour croissant.

| | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **NJ** | 12 | 25 | 4 | 12 | 10 |
| **NM** | 5 | 3 | 5 | 3 | 5 |
| **Desc** | Atelier | Réunion | Entretien | Réunion | Atelier |

<details>
<summary>Correction</summary>

Il ne faut pas trier deux fois, mais écrire une seule comparaison qui tient compte des deux champs. La
fonction `Avant` s'en charge, et le reste est un tri à bulles ordinaire. On permute les enregistrements
entiers, pas leurs champs un par un.

```algo
RDV = Enregistrement
    NJ, NM : Entier
    Desc : Chaîne
Fin
Tab = Tableau de 50 RDV

Fonction Avant(a : RDV, b : RDV) : Booléen
Début
    Retourner a.NM < b.NM Ou (a.NM = b.NM Et a.NJ < b.NJ)
Fin

Procédure Tri_RDV(@T : Tab, N : Entier)
i : Entier
temp : RDV
permute : Booléen
Début
    Répéter
        permute ← faux
        Pour i de 0 à N - 2 Faire
            Si Avant(T[i + 1], T[i]) Alors
                temp ← T[i]
                T[i] ← T[i + 1]
                T[i + 1] ← temp
                permute ← vrai
            Fin Si
        Fin Pour
        N ← N - 1
    Jusqu'à Non permute
Fin

Algorithme Agenda
T : Tab
i : Entier
Début
    T[0].NJ ← 12  T[0].NM ← 5  T[0].Desc ← "Atelier"
    T[1].NJ ← 25  T[1].NM ← 3  T[1].Desc ← "Réunion"
    T[2].NJ ← 4   T[2].NM ← 5  T[2].Desc ← "Entretien"
    T[3].NJ ← 12  T[3].NM ← 3  T[3].Desc ← "Réunion"
    T[4].NJ ← 10  T[4].NM ← 5  T[4].Desc ← "Atelier"
    Tri_RDV(T, 5)
    Pour i de 0 à 4 Faire
        Écrire(T[i].NJ, "/", T[i].NM, " ", T[i].Desc)
    Fin Pour
Fin
```

```text
12/3 Réunion
25/3 Réunion
4/5 Entretien
10/5 Atelier
12/5 Atelier
```

</details>

## 2. D'octal en binaire

Bac 2021, session principale, exercice 3 (4,75 points) :
[sujet](http://www.bacweb.tn/bac/2021/principale/informatique/algorithme.pdf)

Pour convertir en binaire un nombre écrit en base 8, on remplace chacun de ses chiffres par trois bits :
`"524"` donne `101`, `010` et `100`, donc `"101010100"`.

1. Écrivez la fonction `Decimal_Binaire(N)` qui renvoie l'écriture binaire de l'entier `N` dans une chaîne.
2. Écrivez la fonction `Octal_Binaire(Oct)`. Elle range d'abord dans un tableau `T` les trois bits de chaque
   chiffre de 0 à 7, puis elle convertit la chaîne `Oct` avec ce tableau.

<details>
<summary>Correction</summary>

Les restes des divisions par 2 donnent les bits de droite à gauche : on ajoute donc chaque bit **devant** la
chaîne. La boucle `Répéter` est utile pour 0, qui doit donner `"0"` et non une chaîne vide.

Dans le sujet, les cases de `T` sont numérotées par les caractères `"0"` à `"7"`. Ici, `Valeur` transforme le
caractère en numéro de case.

```algo
Tab = Tableau de 8 Chaîne

Fonction Decimal_Binaire(N : Entier) : Chaîne
ch : Chaîne
Début
    ch ← ""
    Répéter
        ch ← Convch(N Mod 2) + ch
        N ← N Div 2
    Jusqu'à N = 0
    Retourner ch
Fin

Fonction Octal_Binaire(Oct : Chaîne) : Chaîne
T : Tab
res : Chaîne
i : Entier
Début
    Pour i de 0 à 7 Faire
        T[i] ← Decimal_Binaire(i)
        Tant que Long(T[i]) < 3 Faire
            T[i] ← "0" + T[i]
        Fin Tant que
    Fin Pour

    res ← ""
    Pour i de 0 à Long(Oct) - 1 Faire
        res ← res + T[Valeur(Oct[i])]
    Fin Pour
    Retourner res
Fin

Algorithme Conversion_octale
Début
    Écrire(Octal_Binaire("524"))
    Écrire(Octal_Binaire("701"))
Fin
```

```text
101010100
111000001
```

</details>

## 3. Quatre cases alignées

Bac 2016, session principale, exercice 2 (3,75 points) :
[sujet](http://www.bacweb.tn/bac/2016/principale/informatique/algorithme.pdf),
[corrigé officiel](http://www.bacweb.tn/bac/2016/principale/informatique/algorithme_c.pdf)

Deux joueurs marquent à tour de rôle les cases d'une grille carrée de `N` lignes, avec `4 ≤ N ≤ 10`. Une case
contient 1 ou 2, le numéro du joueur, ou 0 si elle est libre. Un joueur gagne s'il a marqué quatre cases
voisines sur une même ligne ou une même colonne.

Écrivez la procédure `Gagnant(M, N)` qui affiche le résultat : premier joueur gagnant, deuxième joueur gagnant
ou partie nulle. Ici, le deuxième joueur gagne grâce à la colonne 2 :

| | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| **0** | 0 | 0 | 1 | 0 | 0 | 0 |
| **1** | 0 | 0 | 2 | 0 | 0 | 0 |
| **2** | 0 | 1 | 2 | 1 | 0 | 0 |
| **3** | 0 | 2 | 2 | 1 | 0 | 0 |
| **4** | 1 | 2 | 2 | 2 | 1 | 0 |
| **5** | 1 | 2 | 1 | 1 | 2 | 0 |

<details>
<summary>Correction</summary>

Au lieu de tester quatre cases à la fois, on compte les cases voisines du joueur : le compteur augmente si la
case est à lui et revient à 0 sinon. On ne risque pas de sortir de la grille. Comme elle est carrée, les mêmes
boucles étudient la ligne `i` avec `M[i, j]` et la colonne `i` avec `M[j, i]`.

```algo
Mat = Tableau de 10 lignes * 10 colonnes Entier

Fonction Aligne(M : Mat, N : Entier, joueur : Entier) : Booléen
i, j, ligne, colonne : Entier
Début
    Pour i de 0 à N - 1 Faire
        ligne ← 0
        colonne ← 0
        Pour j de 0 à N - 1 Faire
            Si M[i, j] = joueur Alors
                ligne ← ligne + 1
            Sinon
                ligne ← 0
            Fin Si
            Si M[j, i] = joueur Alors
                colonne ← colonne + 1
            Sinon
                colonne ← 0
            Fin Si
            Si ligne = 4 Ou colonne = 4 Alors
                Retourner vrai
            Fin Si
        Fin Pour
    Fin Pour
    Retourner faux
Fin

Procédure Gagnant(M : Mat, N : Entier)
Début
    Si Aligne(M, N, 1) Alors
        Écrire("Premier joueur gagnant")
    Sinon Si Aligne(M, N, 2) Alors
        Écrire("Deuxième joueur gagnant")
    Sinon
        Écrire("Partie nulle")
    Fin Si
Fin

Algorithme Jeu
M : Mat
grille : Chaîne
i, j : Entier
Début
    grille ← "001000" + "002000" + "012100" + "022100" + "122210" + "121120"
    Pour i de 0 à 5 Faire
        Pour j de 0 à 5 Faire
            M[i, j] ← Valeur(grille[6 * i + j])
        Fin Pour
    Fin Pour
    Gagnant(M, 6)
    M[3, 2] ← 1
    Gagnant(M, 6)
Fin
```

```text
Deuxième joueur gagnant
Partie nulle
```

</details>

## 4. Séquences de somme nulle

Bac 2022, session principale, exercice 2 (3,5 points) :
[sujet](http://www.bacweb.tn/bac/2022/principale/informatique/algorithme_nr.pdf),
[corrigé officiel](http://www.bacweb.tn/bac/2022/principale/informatique/algorithme_nr_c.pdf)

`M` est une matrice carrée de `N` lignes et `N` colonnes d'entiers. On cherche, dans chaque ligne, les
suites d'au moins deux cases voisines dont la somme est 0. Écrivez la procédure `Remplir_F(M, N, @F)`
qui crée un fichier texte. Sa première ligne est le titre « Les séquences contiguës des lignes ».
Chaque ligne suivante décrit une séquence : le numéro de la ligne, la colonne de début et la colonne de fin.

Dans la première ligne de cette matrice, `2 + (-5) + 3 = 0` donne la séquence `0 1 3` :

| | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **0** | 20 | 2 | -5 | 3 | 2 |
| **1** | 10 | 3 | 0 | 60 | 2 |
| **2** | 1 | 2 | -3 | 2 | -2 |
| **3** | 30 | -5 | 40 | 50 | 2 |
| **4** | -7 | 4 | 2 | 1 | -9 |

<details>
<summary>Correction</summary>

Pour chaque début `j`, on ajoute les cases suivantes une par une. La somme est ainsi mise à jour sans
être recalculée. On ne s'arrête pas à la première somme nulle : une séquence plus longue peut commencer
au même endroit, comme `2 0 2` et `2 0 4`.

```algo
Mat = Tableau de 10 lignes * 10 colonnes Entier

Procédure Remplir_F(M : Mat, N : Entier, @F : Texte)
i, j, k, S : Entier
Début
    Ouvrir("Sequences.txt", F, "w")
    Écrire_nl(F, "Les séquences contiguës des lignes")
    Pour i de 0 à N - 1 Faire
        Pour j de 0 à N - 2 Faire
            S ← M[i, j]
            Pour k de j + 1 à N - 1 Faire
                S ← S + M[i, k]
                Si S = 0 Alors
                    Écrire_nl(F, i, " ", j, " ", k)
                Fin Si
            Fin Pour
        Fin Pour
    Fin Pour
    Fermer(F)
Fin

Algorithme Sequences
M : Mat
F : Texte
ligne : Chaîne
Début
    M[0, 0] ← 20  M[0, 1] ← 2   M[0, 2] ← -5  M[0, 3] ← 3   M[0, 4] ← 2
    M[1, 0] ← 10  M[1, 1] ← 3   M[1, 2] ← 0   M[1, 3] ← 60  M[1, 4] ← 2
    M[2, 0] ← 1   M[2, 1] ← 2   M[2, 2] ← -3  M[2, 3] ← 2   M[2, 4] ← -2
    M[3, 0] ← 30  M[3, 1] ← -5  M[3, 2] ← 40  M[3, 3] ← 50  M[3, 4] ← 2
    M[4, 0] ← -7  M[4, 1] ← 4   M[4, 2] ← 2   M[4, 3] ← 1   M[4, 4] ← -9
    Remplir_F(M, 5, F)

    Ouvrir("Sequences.txt", F, "r")
    Tant que Non Fin_fichier(F) Faire
        Lire_ligne(F, ligne)
        Écrire(ligne)
    Fin Tant que
    Fermer(F)
Fin
```

```text
Les séquences contiguës des lignes
0 1 3
0 2 4
2 0 2
2 0 4
2 3 4
4 0 3
```

</details>

## 5. Points cols

Bac 2021, session principale, exercice 2 (4,75 points) :
[sujet](http://www.bacweb.tn/bac/2021/principale/informatique/algorithme.pdf)

Un point col est une case qui contient à la fois le minimum de sa ligne et le maximum de sa colonne.
Écrivez la procédure `Points_cols(M, L, C, F_col)` qui écrit dans un fichier texte chaque point col de
la matrice `M` (`L` lignes, `C` colonnes) : sa valeur, puis sa ligne et sa colonne.

Cette matrice a quatre points cols, tous égaux à 5 :

| | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| **0** | 9 | 5 | 7 | 5 |
| **1** | 4 | 2 | 2 | 3 |
| **2** | 4 | 3 | 3 | 2 |
| **3** | 8 | 5 | 6 | 5 |
| **4** | 7 | 4 | 10 | 4 |

<details>
<summary>Correction</summary>

Chercher le minimum et le maximum pour chaque case referait toujours les mêmes calculs. On les calcule
une seule fois : `MinL[i]` pour chaque ligne et `MaxC[j]` pour chaque colonne. Le sujet propose deux
matrices de 0 et de 1 ; deux tableaux suffisent.

```algo
Mat = Tableau de 20 lignes * 20 colonnes Entier
Tab = Tableau de 20 Entier

Procédure Points_cols(M : Mat, L : Entier, C : Entier, @F_col : Texte)
MinL, MaxC : Tab
i, j : Entier
Début
    Pour i de 0 à L - 1 Faire
        MinL[i] ← M[i, 0]
        Pour j de 1 à C - 1 Faire
            Si M[i, j] < MinL[i] Alors
                MinL[i] ← M[i, j]
            Fin Si
        Fin Pour
    Fin Pour

    Pour j de 0 à C - 1 Faire
        MaxC[j] ← M[0, j]
        Pour i de 1 à L - 1 Faire
            Si M[i, j] > MaxC[j] Alors
                MaxC[j] ← M[i, j]
            Fin Si
        Fin Pour
    Fin Pour

    Ouvrir("F_col.txt", F_col, "w")
    Pour i de 0 à L - 1 Faire
        Pour j de 0 à C - 1 Faire
            Si M[i, j] = MinL[i] Et M[i, j] = MaxC[j] Alors
                Écrire_nl(F_col, M[i, j], " (", i, ",", j, ")")
            Fin Si
        Fin Pour
    Fin Pour
    Fermer(F_col)
Fin

Algorithme Cols
M : Mat
F : Texte
ligne : Chaîne
Début
    M[0, 0] ← 9  M[0, 1] ← 5  M[0, 2] ← 7   M[0, 3] ← 5
    M[1, 0] ← 4  M[1, 1] ← 2  M[1, 2] ← 2   M[1, 3] ← 3
    M[2, 0] ← 4  M[2, 1] ← 3  M[2, 2] ← 3   M[2, 3] ← 2
    M[3, 0] ← 8  M[3, 1] ← 5  M[3, 2] ← 6   M[3, 3] ← 5
    M[4, 0] ← 7  M[4, 1] ← 4  M[4, 2] ← 10  M[4, 3] ← 4
    Points_cols(M, 5, 4, F)

    Ouvrir("F_col.txt", F, "r")
    Tant que Non Fin_fichier(F) Faire
        Lire_ligne(F, ligne)
        Écrire(ligne)
    Fin Tant que
    Fermer(F)
Fin
```

```text
5 (0,1)
5 (0,3)
5 (3,1)
5 (3,3)
```

</details>

## 6. Tours de Hanoï

Bac 2019, session de contrôle, exercice 3 (4 points) :
[sujet](http://www.bacweb.tn/bac/2019/controle/informatique/algorithme.pdf)

Il faut déplacer `N` disques d'une tour de départ `D` à une tour d'arrivée `A`, en passant par une tour
intermédiaire `Inter`. On déplace un seul disque à la fois, et jamais sur un disque plus petit. Cette
procédure affiche les déplacements à faire :

- si `N > 0`, déplacer `N - 1` disques de `D` à `Inter` ;
- afficher « Déplacer un disque de D à A » ;
- déplacer `N - 1` disques de `Inter` à `A`.

Déclarez un enregistrement qui représente un déplacement. Transformez la procédure pour qu'elle range les
déplacements dans le fichier d'enregistrements « Deplace.dat », déjà ouvert par le programme principal. Écrivez
enfin la procédure `Afficher(@F)` qui affiche le contenu de ce fichier.

<details>
<summary>Correction</summary>

Faites confiance à l'appel récursif : il sait déplacer `N - 1` disques, il reste à placer le plus grand. À chaque
appel, seul le rôle des tours change.

Le fichier est ouvert une seule fois, par le programme principal. Si `Hanoi` l'ouvrait, chaque appel
récursif effacerait les déplacements déjà écrits.

```algo
Deplacement = Enregistrement
    Depart, Arrivee : Caractère
Fin
Fiche = Fichier de Deplacement

Procédure Hanoi(N : Entier, D : Caractère, A : Caractère, Inter : Caractère, @F : Fiche)
e : Deplacement
Début
    Si N > 0 Alors
        Hanoi(N - 1, D, Inter, A, F)
        e.Depart ← D
        e.Arrivee ← A
        Écrire(F, e)
        Hanoi(N - 1, Inter, A, D, F)
    Fin Si
Fin

Procédure Afficher(@F : Fiche)
e : Deplacement
Début
    Ouvrir("Deplace.dat", F, "rb")
    Tant que Non Fin_fichier(F) Faire
        Lire(F, e)
        Écrire("Déplacer un disque de ", e.Depart, " à ", e.Arrivee)
    Fin Tant que
    Fermer(F)
Fin

Algorithme Tours
F : Fiche
Début
    Ouvrir("Deplace.dat", F, "wb")
    Hanoi(3, "D", "A", "I", F)
    Fermer(F)
    Afficher(F)
Fin
```

```text
Déplacer un disque de D à A
Déplacer un disque de D à I
Déplacer un disque de A à I
Déplacer un disque de D à A
Déplacer un disque de I à D
Déplacer un disque de I à A
Déplacer un disque de D à A
```

</details>

## 7. Recherche trichotomique

Bac 2022, session principale, exercice 4 (4,5 points) :
[sujet](http://www.bacweb.tn/bac/2022/principale/informatique/algorithme_nr.pdf),
[corrigé officiel](http://www.bacweb.tn/bac/2022/principale/informatique/algorithme_nr_c.pdf)

La recherche dichotomique coupe un tableau trié en deux. La recherche trichotomique le coupe en trois,
aux positions `p1 = (2 * d + f) Div 3` et `p2 = (d + 2 * f) Div 3`, où `d` et `f` sont le début et la fin
de la partie étudiée. Si `x` n'est ni dans `T[p1]` ni dans `T[p2]`, on continue dans la seule partie qui peut
le contenir.

Écrivez la fonction récursive `Rech_Trich(T, d, f, x)` qui renvoie `vrai` si `x` est dans le tableau trié `T`.
Avec `T = [-5, -2, 0, 4, 6, 10, 15, 23]`, elle trouve 10 mais pas 5.

<details>
<summary>Correction</summary>

Il y a deux conditions d'arrêt : la partie est vide (`d > f`), ou `x` est trouvé. Testez la partie vide en
premier : si `x` est plus grand que toutes les cases, `p1` et `p2` finissent par sortir du tableau.

```algo
Tab = Tableau de 100 Entier

Fonction Rech_Trich(T : Tab, d : Entier, f : Entier, x : Entier) : Booléen
p1, p2 : Entier
Début
    Si d > f Alors
        Retourner faux
    Fin Si
    p1 ← (2 * d + f) Div 3
    p2 ← (d + 2 * f) Div 3
    Si x = T[p1] Ou x = T[p2] Alors
        Retourner vrai
    Sinon Si x < T[p1] Alors
        Retourner Rech_Trich(T, d, p1 - 1, x)
    Sinon Si x < T[p2] Alors
        Retourner Rech_Trich(T, p1 + 1, p2 - 1, x)
    Sinon
        Retourner Rech_Trich(T, p2 + 1, f, x)
    Fin Si
Fin

Algorithme Recherche
T : Tab
Début
    T[0] ← -5  T[1] ← -2  T[2] ← 0   T[3] ← 4
    T[4] ← 6   T[5] ← 10  T[6] ← 15  T[7] ← 23
    Écrire(Rech_Trich(T, 0, 7, 10), " ", Rech_Trich(T, 0, 7, 5), " ", Rech_Trich(T, 0, 7, 99))
Fin
```

```text
vrai faux faux
```

</details>

## 8. Tri par insertion dichotomique

Bac 2018, session de contrôle, exercice 3 (4 points) :
[sujet](http://www.bacweb.tn/bac/2018/controle/informatique/algorithme.pdf),
[corrigé officiel](http://www.bacweb.tn/bac/2018/controle/informatique/algorithme_c.pdf)

Le tri par insertion prend les cases une par une et insère chacune à sa place parmi les précédentes, déjà triées.
Ici, on cherche cette place par dichotomie, au lieu d'avancer case par case.

1. Écrivez la fonction récursive `Dichotomie(T, g, d, k)` qui renvoie la position où insérer `k` dans la partie
   triée de `T` située entre les cases `g` et `d`.
2. Écrivez la procédure `Trier(@T, n)` qui trie les `n` entiers de `T` dans l'ordre croissant.

<details>
<summary>Correction</summary>

Quand la partie étudiée est vide (`g > d`), toutes les cases avant `g` sont plus petites que `k` et toutes les
suivantes sont plus grandes : la place de `k` est donc `g`.

Pour insérer, on garde `T[i]` dans une variable, puis on décale les cases vers la droite **en commençant par la
dernière**. Dans l'autre sens, la première valeur recopiée écraserait toutes les autres.

```algo
Tab = Tableau de 20 Entier

Fonction Dichotomie(T : Tab, g : Entier, d : Entier, k : Entier) : Entier
mil : Entier
Début
    Si g > d Alors
        Retourner g
    Fin Si
    mil ← (g + d) Div 2
    Si T[mil] = k Alors
        Retourner mil
    Sinon Si T[mil] > k Alors
        Retourner Dichotomie(T, g, mil - 1, k)
    Sinon
        Retourner Dichotomie(T, mil + 1, d, k)
    Fin Si
Fin

Procédure Trier(@T : Tab, n : Entier)
i, j, p, k : Entier
Début
    Pour i de 1 à n - 1 Faire
        k ← T[i]
        p ← Dichotomie(T, 0, i - 1, k)
        Pour j de i à p + 1 (Pas = -1) Faire
            T[j] ← T[j - 1]
        Fin Pour
        T[p] ← k
    Fin Pour
Fin

Algorithme Tri_insertion
T : Tab
i : Entier
Début
    T[0] ← 14  T[1] ← 3  T[2] ← 27  T[3] ← 3  T[4] ← -8  T[5] ← 30  T[6] ← 14
    Trier(T, 7)
    Pour i de 0 à 6 Faire
        Écrire(T[i])
    Fin Pour
Fin
```

```text
-8
3
3
14
14
27
30
```

</details>

## 9. Exponentielle rapide

Bac 2022, session de contrôle, exercice 2 (5,5 points) :
[sujet](http://www.bacweb.tn/bac/2022/controle/informatique/algorithme_nr.pdf),
[corrigé officiel](http://www.bacweb.tn/bac/2022/controle/informatique/algorithme_nr_c.pdf)

Pour calculer `a ^ n` avec peu de multiplications, on utilise la moitié de l'exposant : `a ^ 10` est le carré de
`a ^ 5`, et `a ^ 5` est le carré de `a ^ 2` multiplié par `a`.

1. Écrivez la fonction récursive `Expo_rapide(a, n)` qui calcule `a ^ n` de cette façon.
2. Écrivez la fonction `Exponentielle(x)` qui calcule e<sup>x</sup> pour un entier naturel `x`, avec la
   somme 1 + x + x²/2! + x³/3! + … Elle s'arrête quand deux sommes successives diffèrent d'au plus 0.00001.
3. Soit f(x) = 1 / (x<sup>n</sup> × e<sup>x</sup>). Écrivez la procédure `Verif(@FLim, n)` qui écrit dans un
   fichier texte f(1), f(2), f(3)… Elle s'arrête après la première valeur inférieure ou égale à 0.00001.

<details>
<summary>Correction</summary>

Dans `Expo_rapide`, rangez le résultat de l'appel récursif dans une variable. Si vous écrivez l'appel deux fois,
chaque appel en lance deux autres, et la méthode n'est plus rapide du tout.

L'écart entre deux sommes successives est le dernier terme ajouté : c'est lui que l'on compare à 0.00001.

Dans le résultat, `e-05` signifie « multiplié par 10 puissance -5 ».

```algo
Fonction Expo_rapide(a : Entier, n : Entier) : Entier
p : Entier
Début
    Si n = 0 Alors
        Retourner 1
    Fin Si
    p ← Expo_rapide(a, n Div 2)
    Si n Mod 2 = 0 Alors
        Retourner p * p
    Sinon
        Retourner a * p * p
    Fin Si
Fin

Fonction Fact(n : Entier) : Entier
Début
    Si n = 0 Alors
        Retourner 1
    Fin Si
    Retourner n * Fact(n - 1)
Fin

Fonction Exponentielle(x : Entier) : Réel
S, terme : Réel
n : Entier
Début
    S ← 1
    n ← 0
    Répéter
        n ← n + 1
        terme ← Expo_rapide(x, n) / Fact(n)
        S ← S + terme
    Jusqu'à terme ≤ 0.00001
    Retourner S
Fin

Procédure Verif(@FLim : Texte, n : Entier)
x : Entier
y : Réel
Début
    Ouvrir("FLim.txt", FLim, "w")
    x ← 0
    Répéter
        x ← x + 1
        y ← 1 / (Expo_rapide(x, n) * Exponentielle(x))
        Écrire_nl(FLim, y)
    Jusqu'à y ≤ 0.00001
    Fermer(FLim)
Fin

Algorithme Limite
F : Texte
ligne : Chaîne
Début
    Écrire("2 ^ 100 = ", Expo_rapide(2, 100))
    Écrire("e = ", Arrondi(Exponentielle(1) * 10000) / 10000)
    Verif(F, 5)
    Ouvrir("FLim.txt", F, "r")
    Tant que Non Fin_fichier(F) Faire
        Lire_ligne(F, ligne)
        Écrire(ligne)
    Fin Tant que
    Fermer(F)
Fin
```

```text
2 ^ 100 = 1267650600228229401496703205376
e = 2.7183
0.3678794821625896
0.004229228478061808
0.0002048850594471057
1.7886366284729745e-05
2.1561430789632414e-06
```

</details>

## 10. Matrice stochastique

Bac 2022, session de contrôle, exercice 3 (4,5 points) :
[sujet](http://www.bacweb.tn/bac/2022/controle/informatique/algorithme_nr.pdf),
[corrigé officiel](http://www.bacweb.tn/bac/2022/controle/informatique/algorithme_nr_c.pdf)

Une matrice carrée est stochastique si toutes ses cases sont comprises entre 0 et 1 et si la somme de
chaque ligne vaut 1. Un tableau `T` de `n` réels est stable pour `M` si le tableau `P` est égal à `T`, avec
`P[j] = M[0, j] * T[0] + M[1, j] * T[1] + … + M[n - 1, j] * T[n - 1]`.

Écrivez les fonctions `Stochastique(M, n)` et `M_Stable(M, n, T)`, qui renvoient un booléen. Le tableau
`T = [3, 6, 1]` est stable pour cette matrice stochastique :

| | 0 | 1 | 2 |
|---|---|---|---|
| **0** | 0.5 | 0.3 | 0.2 |
| **1** | 0.2 | 0.8 | 0 |
| **2** | 0.3 | 0.3 | 0.4 |

<details>
<summary>Correction</summary>

Le piège est la comparaison de deux réels. L'ordinateur les arrondit : `0.1 + 0.2 = 0.3` donne `faux`.
On ne teste donc pas l'égalité, mais si l'écart est très petit. Au bac, `S ≠ 1` est accepté, le corrigé
officiel l'utilise.

```algo
Mat = Tableau de 10 lignes * 10 colonnes Réel
Tab = Tableau de 10 Réel

Fonction Egaux(a : Réel, b : Réel) : Booléen
Début
    Retourner Abs(a - b) < 0.000001
Fin

Fonction Stochastique(M : Mat, n : Entier) : Booléen
S : Réel
i, j : Entier
Début
    Pour i de 0 à n - 1 Faire
        S ← 0
        Pour j de 0 à n - 1 Faire
            Si M[i, j] < 0 Ou M[i, j] > 1 Alors
                Retourner faux
            Fin Si
            S ← S + M[i, j]
        Fin Pour
        Si Non Egaux(S, 1) Alors
            Retourner faux
        Fin Si
    Fin Pour
    Retourner vrai
Fin

Fonction M_Stable(M : Mat, n : Entier, T : Tab) : Booléen
P : Réel
i, j : Entier
Début
    Pour j de 0 à n - 1 Faire
        P ← 0
        Pour i de 0 à n - 1 Faire
            P ← P + M[i, j] * T[i]
        Fin Pour
        Si Non Egaux(P, T[j]) Alors
            Retourner faux
        Fin Si
    Fin Pour
    Retourner vrai
Fin

Algorithme Matrices
M : Mat
T : Tab
Début
    M[0, 0] ← 0.5  M[0, 1] ← 0.3  M[0, 2] ← 0.2
    M[1, 0] ← 0.2  M[1, 1] ← 0.8  M[1, 2] ← 0
    M[2, 0] ← 0.3  M[2, 1] ← 0.3  M[2, 2] ← 0.4
    T[0] ← 3  T[1] ← 6  T[2] ← 1
    Écrire("Stochastique : ", Stochastique(M, 3))
    Écrire("T est stable : ", M_Stable(M, 3, T))
    T[0] ← 4
    Écrire("Avec T[0] = 4 : ", M_Stable(M, 3, T))
Fin
```

```text
Stochastique : vrai
T est stable : vrai
Avec T[0] = 4 : faux
```

</details>

## 11. Nombres triangulaires carrés

Bac 2021, session de contrôle, exercice 3 (5,5 points) :
[sujet](http://www.bacweb.tn/bac/2021/controle/informatique/algorithme.pdf)

Un entier naturel non nul est triangulaire s'il est de la forme `1 + 2 + 3 + … + n = n * (n + 1) / 2`. Il est
triangulaire carré s'il est aussi le carré d'un entier `m`. Ainsi, 6 est triangulaire (`n = 3`) sans être un
carré, et 36 est triangulaire carré : `n = 8` et `m = 6`.

1. Écrivez la fonction `Triangulaire(Nbre)` qui renvoie `n` si `Nbre` est triangulaire, et 0 sinon.
2. Écrivez la fonction `Triangulaire_carre(Nbre)` qui renvoie `m` si `Nbre` est triangulaire carré, et 0 sinon.
3. Écrivez la procédure `Remplir(@T, k)` qui range les `k` premiers nombres triangulaires carrés dans un tableau
   d'enregistrements, avec leurs valeurs de `n` et de `m`.

<details>
<summary>Correction</summary>

Une boucle peut chercher `n`, mais un calcul suffit. Comme `2 * Nbre = n * (n + 1)` est compris entre le carré
de `n` et celui de `n + 1`, `n` est la partie entière de la racine carrée de `2 * Nbre`. Il reste à vérifier.

Ces nombres sont très rares. Dans `Remplir`, il ne faut donc pas essayer tous les entiers : on passe d'un nombre
triangulaire au suivant en ajoutant `n`.

```algo
Fiche = Enregistrement
    Nbre, n, m : Entier
Fin
Tab = Tableau de 20 Fiche

Fonction Triangulaire(Nbre : Entier) : Entier
n : Entier
Début
    n ← Ent(Racine_carré(2 * Nbre))
    Si n * (n + 1) = 2 * Nbre Alors
        Retourner n
    Fin Si
    Retourner 0
Fin

Fonction Triangulaire_carre(Nbre : Entier) : Entier
m : Entier
Début
    m ← Ent(Racine_carré(Nbre))
    Si m * m = Nbre Et Triangulaire(Nbre) ≠ 0 Alors
        Retourner m
    Fin Si
    Retourner 0
Fin

Procédure Remplir(@T : Tab, k : Entier)
i, n, Nbre : Entier
Début
    i ← 0
    n ← 0
    Nbre ← 0
    Tant que i < k Faire
        n ← n + 1
        Nbre ← Nbre + n
        Si Triangulaire_carre(Nbre) ≠ 0 Alors
            T[i].Nbre ← Nbre
            T[i].n ← Triangulaire(Nbre)
            T[i].m ← Triangulaire_carre(Nbre)
            i ← i + 1
        Fin Si
    Fin Tant que
Fin

Algorithme Nombres_triangulaires
T : Tab
i : Entier
Début
    Remplir(T, 5)
    Pour i de 0 à 4 Faire
        Écrire(T[i].Nbre, " : n = ", T[i].n, ", m = ", T[i].m)
    Fin Pour
Fin
```

```text
1 : n = 1, m = 1
36 : n = 8, m = 6
1225 : n = 49, m = 35
41616 : n = 288, m = 204
1413721 : n = 1681, m = 1189
```

</details>

## 12. Lignes et colonnes symétriques

Bac 2016, session de contrôle, exercice 5 (5,25 points) :
[sujet](http://www.bacweb.tn/bac/2016/controle/informatique/algorithme.pdf)

Une ligne ou une colonne d'une matrice de lettres est symétrique si ses lettres forment un palindrome, un mot
qui se lit de la même façon dans les deux sens. Écrivez la procédure `L_C_Sym(M, N, @F)` qui crée le fichier
« Symetrie.txt » avec quatre lignes : les lignes symétriques de `M` séparées par `*`, leur nombre, les colonnes
symétriques séparées par `*`, puis leur nombre.

Dans cette matrice, deux lignes et une colonne sont symétriques :

| | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **0** | G | B | E | B | G |
| **1** | N | A | R | O | U |
| **2** | E | I | M | L | C |
| **3** | M | A | L | A | M |
| **4** | O | B | E | W | G |

<details>
<summary>Correction</summary>

Le travail est le même pour les lignes et pour les colonnes ; seule change la façon de lire le mot. On
l'écrit donc une seule fois, dans `Traiter`, avec un booléen qui dit s'il faut lire une ligne ou une colonne.

Le séparateur se place **avant** chaque mot, sauf le premier. Ainsi, il n'y a pas de `*` en trop à la fin.

```algo
Mat = Tableau de 15 lignes * 15 colonnes Caractère

Fonction Palindrome(ch : Chaîne) : Booléen
i : Entier
Début
    Pour i de 0 à Long(ch) Div 2 - 1 Faire
        Si ch[i] ≠ ch[Long(ch) - 1 - i] Alors
            Retourner faux
        Fin Si
    Fin Pour
    Retourner vrai
Fin

Fonction Mot(M : Mat, N : Entier, i : Entier, en_ligne : Booléen) : Chaîne
ch : Chaîne
j : Entier
Début
    ch ← ""
    Pour j de 0 à N - 1 Faire
        Si en_ligne Alors
            ch ← ch + M[i, j]
        Sinon
            ch ← ch + M[j, i]
        Fin Si
    Fin Pour
    Retourner ch
Fin

Procédure Traiter(M : Mat, N : Entier, en_ligne : Booléen, @F : Texte)
res, ch : Chaîne
i, nb : Entier
Début
    res ← ""
    nb ← 0
    Pour i de 0 à N - 1 Faire
        ch ← Mot(M, N, i, en_ligne)
        Si Palindrome(ch) Alors
            Si nb > 0 Alors
                res ← res + "*"
            Fin Si
            res ← res + ch
            nb ← nb + 1
        Fin Si
    Fin Pour
    Écrire_nl(F, res)
    Écrire_nl(F, nb)
Fin

Procédure L_C_Sym(M : Mat, N : Entier, @F : Texte)
Début
    Ouvrir("Symetrie.txt", F, "w")
    Traiter(M, N, vrai, F)
    Traiter(M, N, faux, F)
    Fermer(F)
Fin

Algorithme Symetries
M : Mat
F : Texte
lettres, ligne : Chaîne
i, j : Entier
Début
    lettres ← "GBEBG" + "NAROU" + "EIMLC" + "MALAM" + "OBEWG"
    Pour i de 0 à 4 Faire
        Pour j de 0 à 4 Faire
            M[i, j] ← lettres[5 * i + j]
        Fin Pour
    Fin Pour
    L_C_Sym(M, 5, F)

    Ouvrir("Symetrie.txt", F, "r")
    Tant que Non Fin_fichier(F) Faire
        Lire_ligne(F, ligne)
        Écrire(ligne)
    Fin Tant que
    Fermer(F)
Fin
```

```text
GBEBG*MALAM
2
BAIAB
1
```

</details>

## 13. Vérifier des RIB

Bac 2016, session principale, exercice 3 (4,5 points) :
[sujet](http://www.bacweb.tn/bac/2016/principale/informatique/algorithme.pdf),
[corrigé officiel](http://www.bacweb.tn/bac/2016/principale/informatique/algorithme_c.pdf)

Un RIB identifie un compte bancaire avec 20 chiffres : la banque (2 chiffres), l'agence (3), le numéro du compte
(13) et une clé (2). Pour calculer la clé, prenez le nombre formé par les 18 premiers chiffres, multipliez-le
par 100, calculez le reste de sa division par 97, puis soustrayez ce reste de 97. Un RIB est valide si sa clé est
égale à la clé calculée.

Par exemple, `10407024006753248120` est valide : le reste est 77, et 97 - 77 = 20.

Le fichier « RIB.txt » contient un RIB par ligne. Écrivez la procédure `TRIB(@F, @FV)` qui range les RIB valides
dans « RIB_valide.txt », triés par code de banque croissant. Écrivez aussi la fonction `Mod97(ch)`, qui renvoie
le reste de la division par 97 d'un grand nombre donné dans une chaîne. Le sujet, lui, la fournissait.

<details>
<summary>Correction</summary>

Un nombre de 20 chiffres est trop grand pour un entier dans la plupart des langages. `Mod97` fait donc la
division comme à la main, chiffre par chiffre : on garde le reste, on le multiplie par 10 et on ajoute le chiffre
suivant.

On ne peut pas trier directement un fichier texte : on range les RIB valides dans un tableau, on le trie, puis on
écrit le fichier.

```algo
Tab = Tableau de 100 Chaîne

Fonction Mod97(ch : Chaîne) : Entier
r, i : Entier
Début
    r ← 0
    Pour i de 0 à Long(ch) - 1 Faire
        r ← (r * 10 + Valeur(ch[i])) Mod 97
    Fin Pour
    Retourner r
Fin

Fonction Valide(rib : Chaîne) : Booléen
Début
    Retourner Valeur(Sous_chaîne(rib, 18, 20)) = 97 - Mod97(Sous_chaîne(rib, 0, 18) + "00")
Fin

Procédure Trier(@T : Tab, n : Entier)
i, j, min : Entier
temp : Chaîne
Début
    Pour i de 0 à n - 2 Faire
        min ← i
        Pour j de i + 1 à n - 1 Faire
            Si Sous_chaîne(T[j], 0, 2) < Sous_chaîne(T[min], 0, 2) Alors
                min ← j
            Fin Si
        Fin Pour
        temp ← T[i]
        T[i] ← T[min]
        T[min] ← temp
    Fin Pour
Fin

Procédure TRIB(@F : Texte, @FV : Texte)
T : Tab
rib : Chaîne
i, n : Entier
Début
    n ← 0
    Ouvrir("RIB.txt", F, "r")
    Tant que Non Fin_fichier(F) Faire
        Lire_ligne(F, rib)
        Si Valide(rib) Alors
            T[n] ← rib
            n ← n + 1
        Fin Si
    Fin Tant que
    Fermer(F)

    Trier(T, n)
    Ouvrir("RIB_valide.txt", FV, "w")
    Pour i de 0 à n - 1 Faire
        Écrire_nl(FV, T[i])
    Fin Pour
    Fermer(FV)
Fin

Algorithme Banque
F, FV : Texte
ligne : Chaîne
Début
    Ouvrir("RIB.txt", F, "w")
    Écrire_nl(F, "25108000555000111203")
    Écrire_nl(F, "10407024006753248120")
    Écrire_nl(F, "10407024006753248121")
    Écrire_nl(F, "04010000987654321040")
    Écrire_nl(F, "08042000123456789108")
    Fermer(F)

    TRIB(F, FV)
    Ouvrir("RIB_valide.txt", FV, "r")
    Tant que Non Fin_fichier(FV) Faire
        Lire_ligne(FV, ligne)
        Écrire(ligne)
    Fin Tant que
    Fermer(FV)
Fin
```

```text
04010000987654321040
08042000123456789108
10407024006753248120
25108000555000111203
```

</details>

## 14. Suite de Thue-Morse

Bac 2021, session de contrôle, exercice 4 (7 points) :
[sujet](http://www.bacweb.tn/bac/2021/controle/informatique/algorithme.pdf)

Chaque terme de cette suite est une chaîne de bits : `U0 = "0"`, `U1 = "01"`, `U2 = "0110"`, `U3 = "01101001"`.
Le terme `Un` contient `2 ^ n` bits. On numérote ses bits à partir de 0. Il y a deux façons de les trouver :

- **Méthode 1.** Le bit 0 vaut 0. Le bit `i` est égal au bit `i Div 2` si `i` est pair, à son contraire sinon.
- **Méthode 2.** Le bit `i` est le reste de la division par 2 de la somme des chiffres de `i` en binaire.

Écrivez les fonctions `Methode1(n)` et `Methode2(n)`, qui renvoient `Un`, puis la procédure `Remplir(F_T, k)`
qui écrit les `k` premiers termes dans un fichier texte, un par ligne.

<details>
<summary>Correction</summary>

La méthode 1 garde les bits dans un tableau, car chaque bit dépend d'un bit plus ancien. La méthode 2
calcule chaque bit seul, sans tableau. Le programme compare les deux.

```algo
Tab = Tableau de 1024 Entier

Fonction Methode1(n : Entier) : Chaîne
B : Tab
i : Entier
ch : Chaîne
Début
    B[0] ← 0
    ch ← "0"
    Pour i de 1 à 2 ^ n - 1 Faire
        Si i Mod 2 = 0 Alors
            B[i] ← B[i Div 2]
        Sinon
            B[i] ← 1 - B[i Div 2]
        Fin Si
        ch ← ch + Convch(B[i])
    Fin Pour
    Retourner ch
Fin

Fonction Somme_bits(i : Entier) : Entier
S : Entier
Début
    S ← 0
    Tant que i > 0 Faire
        S ← S + i Mod 2
        i ← i Div 2
    Fin Tant que
    Retourner S
Fin

Fonction Methode2(n : Entier) : Chaîne
i : Entier
ch : Chaîne
Début
    ch ← ""
    Pour i de 0 à 2 ^ n - 1 Faire
        ch ← ch + Convch(Somme_bits(i) Mod 2)
    Fin Pour
    Retourner ch
Fin

Procédure Remplir(@F_T : Texte, k : Entier)
n : Entier
Début
    Ouvrir("Thue_Morse.txt", F_T, "w")
    Pour n de 0 à k - 1 Faire
        Écrire_nl(F_T, Methode1(n))
    Fin Pour
    Fermer(F_T)
Fin

Algorithme Thue_Morse
F : Texte
ligne : Chaîne
Début
    Remplir(F, 5)
    Ouvrir("Thue_Morse.txt", F, "r")
    Tant que Non Fin_fichier(F) Faire
        Lire_ligne(F, ligne)
        Écrire(ligne)
    Fin Tant que
    Fermer(F)
    Écrire("Les deux méthodes sont d'accord : ", Methode1(8) = Methode2(8))
Fin
```

```text
0
01
0110
01101001
0110100110010110
Les deux méthodes sont d'accord : vrai
```

</details>

## 15. Nombres brésiliens

Bac 2022, session principale, exercice 5 (7 points) :
[sujet](http://www.bacweb.tn/bac/2022/principale/informatique/algorithme_nr.pdf),
[corrigé officiel](http://www.bacweb.tn/bac/2022/principale/informatique/algorithme_nr_c.pdf)

Un entier `N` est brésilien s'il existe une base `B`, avec `2 ≤ B ≤ N - 2`, dans laquelle tous ses chiffres
sont égaux. Par exemple, 7 s'écrit 111 en base 2, 20 s'écrit 22 en base 9 et 204 s'écrit CC en base 16. En
revanche, 9 n'est pas brésilien.

Le fichier « Nombres.txt » contient un entier par ligne. Écrivez la procédure `Gen_Bres(@Ft, @F)` qui cherche
les nombres brésiliens de ce fichier, dans les bases 2 à 16, et les range dans un fichier d'enregistrements.
Chaque enregistrement contient le nombre `N`, la plus petite base `B` qui convient et l'écriture `Rep` de
`N` dans cette base.

<details>
<summary>Correction</summary>

On découpe le travail : `Base10B` convertit, `Tous_egaux` vérifie les chiffres et `Gen_Bres` parcourt les
bases. La boucle s'arrête à la première base trouvée. Elle ne dépasse ni 16 ni `N - 2`, ce qui écarte
aussi les très petits nombres.

```algo
Bresilien = Enregistrement
    N, B : Entier
    Rep : Chaîne
Fin
Fiche = Fichier de Bresilien

Fonction Base10B(N : Entier, B : Entier) : Chaîne
chiffres, ch : Chaîne
Début
    chiffres ← "0123456789ABCDEF"
    ch ← ""
    Répéter
        ch ← chiffres[N Mod B] + ch
        N ← N Div B
    Jusqu'à N = 0
    Retourner ch
Fin

Fonction Tous_egaux(ch : Chaîne) : Booléen
i : Entier
Début
    i ← 1
    Tant que i < Long(ch) Et ch[i] = ch[0] Faire
        i ← i + 1
    Fin Tant que
    Retourner i = Long(ch)
Fin

Procédure Gen_Bres(@Ft : Texte, @F : Fiche)
e : Bresilien
ligne : Chaîne
trouve : Booléen
Début
    Ouvrir("Nombres.txt", Ft, "r")
    Ouvrir("F_Bresilien.dat", F, "wb")
    Tant que Non Fin_fichier(Ft) Faire
        Lire_ligne(Ft, ligne)
        e.N ← Valeur(ligne)
        e.B ← 2
        trouve ← faux
        Tant que Non trouve Et e.B ≤ 16 Et e.B ≤ e.N - 2 Faire
            e.Rep ← Base10B(e.N, e.B)
            Si Tous_egaux(e.Rep) Alors
                trouve ← vrai
                Écrire(F, e)
            Sinon
                e.B ← e.B + 1
            Fin Si
        Fin Tant que
    Fin Tant que
    Fermer(Ft)
    Fermer(F)
Fin

Algorithme Nombres_bresiliens
Ft : Texte
F : Fiche
e : Bresilien
Début
    Ouvrir("Nombres.txt", Ft, "w")
    Écrire_nl(Ft, 7)
    Écrire_nl(Ft, 9)
    Écrire_nl(Ft, 3124)
    Écrire_nl(Ft, 1170)
    Écrire_nl(Ft, 20)
    Écrire_nl(Ft, 204)
    Fermer(Ft)

    Gen_Bres(Ft, F)
    Ouvrir("F_Bresilien.dat", F, "rb")
    Tant que Non Fin_fichier(F) Faire
        Lire(F, e)
        Écrire(e.N, " s'écrit ", e.Rep, " en base ", e.B)
    Fin Tant que
    Fermer(F)
Fin
```

```text
7 s'écrit 111 en base 2
3124 s'écrit 44444 en base 5
1170 s'écrit 2222 en base 8
20 s'écrit 22 en base 9
204 s'écrit CC en base 16
```

</details>

## 16. Nettoyer un texte

Bac 2020, session de contrôle, exercice 5 (6,5 points) :
[sujet](http://www.bacweb.tn/bac/2020/controle/informatique/algorithme.pdf)

Le fichier « Source.txt » est mal tapé. Écrivez la procédure `Nettoi_F(@S, @R)` qui crée « Resultat.txt »
en respectant ces règles :

- il n'y a jamais deux espaces de suite ;
- une ligne qui commence par une lettre commence par une majuscule ;
- il n'y a pas d'espace avant un point ou une virgule, et il y en a un après ;
- après un point, une lettre devient une majuscule. Le dernier point d'une ligne n'est suivi de rien.

Par exemple, `un    ensemble de données .ces données , ici .` devient `Un ensemble de données. Ces données, ici.`

<details>
<summary>Correction</summary>

Corriger la ligne avec une suite de `Pos` et d'`Effacer` devient vite compliqué. Il est plus simple de
construire une nouvelle chaîne, caractère par caractère, avec deux booléens : `espace` (un espace est à
écrire avant le prochain mot) et `majuscule` (le prochain caractère prend une majuscule). Un espace n'est écrit
que si un mot le suit : ceux de la fin de la ligne disparaissent donc tout seuls.

```algo
Fonction Nettoyer(ligne : Chaîne) : Chaîne
res, c : Chaîne
espace, majuscule : Booléen
i : Entier
Début
    res ← ""
    espace ← faux
    majuscule ← vrai
    Pour i de 0 à Long(ligne) - 1 Faire
        c ← ligne[i]
        Si c = " " Alors
            espace ← vrai
        Sinon Si c ∈ {".", ","} Alors
            res ← res + c
            espace ← vrai
            Si c = "." Alors
                majuscule ← vrai
            Fin Si
        Sinon
            Si espace Et res ≠ "" Alors
                res ← res + " "
            Fin Si
            Si majuscule Alors
                c ← Majus(c)
            Fin Si
            res ← res + c
            espace ← faux
            majuscule ← faux
        Fin Si
    Fin Pour
    Retourner res
Fin

Procédure Nettoi_F(@S : Texte, @R : Texte)
ligne : Chaîne
Début
    Ouvrir("Source.txt", S, "r")
    Ouvrir("Resultat.txt", R, "w")
    Tant que Non Fin_fichier(S) Faire
        Lire_ligne(S, ligne)
        Écrire_nl(R, Nettoyer(ligne))
    Fin Tant que
    Fermer(S)
    Fermer(R)
Fin

Algorithme Nettoyage
S, R : Texte
ligne : Chaîne
Début
    Ouvrir("Source.txt", S, "w")
    Écrire_nl(S, "un fichier    est un    ensemble de    données .ces données sont stockées .")
    Écrire_nl(S, "l'accès à un    fichier  peut se faire de deux façons , séquentiel ou direct.")
    Écrire_nl(S, "le    contenu    d'un fichier texte    représente une suite de caractères")
    Fermer(S)

    Nettoi_F(S, R)
    Ouvrir("Resultat.txt", R, "r")
    Tant que Non Fin_fichier(R) Faire
        Lire_ligne(R, ligne)
        Écrire(ligne)
    Fin Tant que
    Fermer(R)
Fin
```

```text
Un fichier est un ensemble de données. Ces données sont stockées.
L'accès à un fichier peut se faire de deux façons, séquentiel ou direct.
Le contenu d'un fichier texte représente une suite de caractères
```

</details>

## 17. Codage de Fibonacci

Bac 2016, session principale, exercice 4 (8,5 points) :
[sujet](http://www.bacweb.tn/bac/2016/principale/informatique/algorithme.pdf),
[corrigé officiel](http://www.bacweb.tn/bac/2016/principale/informatique/algorithme_c.pdf)

Ce code sert à compresser des données. Pour coder un entier `K` strictement positif, par exemple 50 :

1. Calculez les termes de la suite de Fibonacci inférieurs ou égaux à `K`, sans le premier 1 :
   `1 2 3 5 8 13 21 34`.
2. Décomposez `K` en une somme de ces termes, en commençant par le plus grand : `50 = 34 + 13 + 3`.
3. Écrivez `1` sous chaque terme utilisé et `0` sous les autres : `00100101`.
4. Ajoutez un `1` à la fin : le code de 50 est `001001011`.

Écrivez un programme, découpé en modules, qui saisit `K` et affiche son code.

<details>
<summary>Correction</summary>

Les termes sont calculés du plus petit au plus grand, mais la décomposition commence par le plus grand. On
parcourt donc le tableau à l'envers, et on ajoute chaque bit **devant** la chaîne pour garder le bon ordre.

La décomposition n'utilise jamais deux termes voisins, car leur somme est le terme suivant. `11` n'apparaît donc
qu'à la fin du code : c'est ce qui permet de séparer des codes écrits à la suite.

Ce programme code trois valeurs fixes. Pour l'examen, remplacez-les par une saisie contrôlée,
`Répéter Lire(K) Jusqu'à K > 0`.

```algo
Tab = Tableau de 100 Entier

Procédure Termes(@U : Tab, @n : Entier, K : Entier)
suivant : Entier
Début
    U[0] ← 1
    n ← 1
    suivant ← 2
    Tant que suivant ≤ K Faire
        U[n] ← suivant
        suivant ← U[n] + U[n - 1]
        n ← n + 1
    Fin Tant que
Fin

Fonction Code(U : Tab, n : Entier, K : Entier) : Chaîne
i : Entier
ch : Chaîne
Début
    ch ← ""
    Pour i de n - 1 à 0 (Pas = -1) Faire
        Si U[i] ≤ K Alors
            K ← K - U[i]
            ch ← "1" + ch
        Sinon
            ch ← "0" + ch
        Fin Si
    Fin Pour
    Retourner ch + "1"
Fin

Procédure Coder(K : Entier)
U : Tab
n : Entier
Début
    Termes(U, n, K)
    Écrire(K, " : ", Code(U, n, K))
Fin

Algorithme Codage_Fibo
Début
    Coder(50)
    Coder(1)
    Coder(34)
Fin
```

```text
50 : 001001011
1 : 11
34 : 000000011
```

</details>

## 18. Multiplication d'Ibn Al Banna

Bac 2018, session principale, problème (10 points) :
[sujet](http://www.bacweb.tn/bac/2018/principale/informatique/algorithme.pdf),
[corrigé officiel](http://www.bacweb.tn/bac/2018/principale/informatique/algorithme_c.pdf)

Cette méthode du mathématicien marocain Ibn Al Banna multiplie deux entiers `A` et `B` avec un tableau :

1. Écrivez les deux nombres avec le même nombre de chiffres `n`, en ajoutant des zéros à gauche : 7842 et 0035.
2. Remplissez une matrice : `M[i, j]` est le produit du chiffre `i` de `A` par le chiffre `j` de `B`. Coupez
   chaque produit en deux parties, les dizaines et les unités. Par exemple, 56 devient 5 et 6.
3. Additionnez les nombres le long de chaque diagonale. On obtient un tableau `R` de `2 * n` cases :
   `0 0 2 6 14 4 7 0`.
4. Propagez les retenues de droite à gauche : 14 devient 4, et 1 est ajouté à 6. On lit le résultat :
   `00274470`, donc 7842 × 35 = 274470.

Écrivez un programme qui saisit `A` et `B`, compris entre 10 et 10000, et affiche leur produit de cette façon.
Prévoyez au moins une procédure pour les diagonales et une autre pour les retenues.

<details>
<summary>Correction</summary>

Il faut trouver dans quelle diagonale tombe chaque partie. Les unités de `M[i, j]` vont dans `R[i + j + 1]`
et ses dizaines dans `R[i + j]`, une case plus à gauche. Vérifiez avec le dernier produit, `i = j = n - 1` :
ses unités vont dans la dernière case, `R[2 * n - 1]`.

Ce programme utilise l'exemple du sujet. Remplacez `A ← 7842` par une saisie contrôlée,
`Répéter Lire(A) Jusqu'à A ∈ [10..10000]`, et faites de même pour `B`.

```algo
Mat = Tableau de 5 lignes * 5 colonnes Entier
Tab = Tableau de 10 Entier

Fonction Completer(ch : Chaîne, n : Entier) : Chaîne
Début
    Tant que Long(ch) < n Faire
        ch ← "0" + ch
    Fin Tant que
    Retourner ch
Fin

Procédure Remplir(@M : Mat, CA : Chaîne, CB : Chaîne, n : Entier)
i, j : Entier
Début
    Pour i de 0 à n - 1 Faire
        Pour j de 0 à n - 1 Faire
            M[i, j] ← Valeur(CA[i]) * Valeur(CB[j])
        Fin Pour
    Fin Pour
Fin

Procédure Diag(M : Mat, @R : Tab, n : Entier)
i, j : Entier
Début
    Pour i de 0 à 2 * n - 1 Faire
        R[i] ← 0
    Fin Pour
    Pour i de 0 à n - 1 Faire
        Pour j de 0 à n - 1 Faire
            R[i + j] ← R[i + j] + M[i, j] Div 10
            R[i + j + 1] ← R[i + j + 1] + M[i, j] Mod 10
        Fin Pour
    Fin Pour
Fin

Procédure Mise_a_jour(@R : Tab, taille : Entier)
i : Entier
Début
    Pour i de taille - 1 à 1 (Pas = -1) Faire
        R[i - 1] ← R[i - 1] + R[i] Div 10
        R[i] ← R[i] Mod 10
    Fin Pour
Fin

Fonction Concatener(R : Tab, taille : Entier) : Chaîne
i : Entier
ch : Chaîne
Début
    ch ← ""
    Pour i de 0 à taille - 1 Faire
        ch ← ch + Convch(R[i])
    Fin Pour
    Retourner ch
Fin

Algorithme Ibn_Al_Banna
A, B, n : Entier
CA, CB : Chaîne
M : Mat
R : Tab
Début
    A ← 7842
    B ← 35
    n ← Long(Convch(A))
    Si Long(Convch(B)) > n Alors
        n ← Long(Convch(B))
    Fin Si
    CA ← Completer(Convch(A), n)
    CB ← Completer(Convch(B), n)
    Remplir(M, CA, CB, n)
    Diag(M, R, n)
    Mise_a_jour(R, 2 * n)
    Écrire(CA, " x ", CB, " = ", Concatener(R, 2 * n))
    Écrire("Vérification : ", Valeur(Concatener(R, 2 * n)) = A * B)
Fin
```

```text
7842 x 0035 = 00274470
Vérification : vrai
```

</details>

## 19. Chiffrement par OU exclusif

Bac 2019, session de contrôle, problème (11 points) :
[sujet](http://www.bacweb.tn/bac/2019/controle/informatique/algorithme.pdf)

La clé est une chaîne de `N` bits, et `N` est un multiple de 7. Chaque caractère du message est représenté
par son code ASCII écrit sur 7 bits. Pour chiffrer un message :

1. Ajoutez des `\` à la fin du message, jusqu'à ce que son nombre de bits soit un multiple de `N`.
2. Remplacez chaque caractère par ses 7 bits.
3. Découpez le résultat en blocs de `N` bits et combinez chaque bloc avec la clé, bit par bit, avec le OU
   exclusif : deux bits égaux donnent 0, deux bits différents donnent 1.

Avec la clé `10101100101101`, le message `Savon` devient `Savon\`, puis
`000010110011000100000100001001110001110001`.

Écrivez un programme qui chiffre « Initial.txt » ligne par ligne et range le résultat dans « Final.txt ».

<details>
<summary>Correction</summary>

Inutile de créer vraiment les blocs. Le bit `i` du message est toujours combiné avec le bit `i Mod N` de la
clé : quand on arrive au bout de la clé, on revient à son début.

Chiffrer deux fois avec la même clé redonne le message de départ. Vous pouvez donc prolonger l'exercice
et écrire le programme qui déchiffre « Final.txt ».

```algo
Fonction Binaire7(d : Entier) : Chaîne
ch : Chaîne
i : Entier
Début
    ch ← ""
    Pour i de 1 à 7 Faire
        ch ← Convch(d Mod 2) + ch
        d ← d Div 2
    Fin Pour
    Retourner ch
Fin

Fonction Crypter(msg : Chaîne, cle : Chaîne) : Chaîne
bits, res : Chaîne
i, N : Entier
Début
    N ← Long(cle)
    Tant que Long(msg) * 7 Mod N ≠ 0 Faire
        msg ← msg + "\"
    Fin Tant que

    bits ← ""
    Pour i de 0 à Long(msg) - 1 Faire
        bits ← bits + Binaire7(Ord(msg[i]))
    Fin Pour

    res ← ""
    Pour i de 0 à Long(bits) - 1 Faire
        Si bits[i] = cle[i Mod N] Alors
            res ← res + "0"
        Sinon
            res ← res + "1"
        Fin Si
    Fin Pour
    Retourner res
Fin

Procédure Crypter_fichier(@F1 : Texte, @F2 : Texte, cle : Chaîne)
ligne : Chaîne
Début
    Ouvrir("Initial.txt", F1, "r")
    Ouvrir("Final.txt", F2, "w")
    Tant que Non Fin_fichier(F1) Faire
        Lire_ligne(F1, ligne)
        Écrire_nl(F2, Crypter(ligne, cle))
    Fin Tant que
    Fermer(F1)
    Fermer(F2)
Fin

Algorithme OU_exclusif
F1, F2 : Texte
ligne : Chaîne
Début
    Ouvrir("Initial.txt", F1, "w")
    Écrire_nl(F1, "Savon")
    Écrire_nl(F1, "Bac")
    Fermer(F1)

    Crypter_fichier(F1, F2, "10101100101101")
    Ouvrir("Final.txt", F2, "r")
    Tant que Non Fin_fichier(F2) Faire
        Lire_ligne(F2, ligne)
        Écrire(ligne)
    Fin Tant que
    Fermer(F2)
Fin
```

```text
000010110011000100000100001001110001110001
0010100100110001101011110001
```

</details>

## 20. Chiffrement par mot-clé

Bac 2019, session principale, problème (10 points) :
[sujet](http://www.bacweb.tn/bac/2019/principale/informatique/algorithme.pdf)

Le message contient au plus 18 caractères : des lettres minuscules, des chiffres et des espaces.

1. La matrice `M1`, de 6 lignes et 6 colonnes, contient les 26 lettres et les 10 chiffres dans le désordre. Ses
   lignes et ses colonnes sont repérées par les lettres A à F. Remplacez chaque caractère du message par
   la lettre de sa ligne suivie de la lettre de sa colonne. Un espace ne change pas.
2. La matrice `M2` a 7 lignes et 6 colonnes. Écrivez sur sa première ligne un mot-clé de 6 lettres
   majuscules différentes, puis le message obtenu, ligne par ligne. Les cases qui restent contiennent un espace.
3. Triez les colonnes de `M2` pour que les lettres du mot-clé soient dans l'ordre alphabétique. Chaque
   colonne se déplace en entier.
4. Lisez `M2` colonne par colonne, sans la première ligne : c'est le message chiffré.

Écrivez le programme. Testez-le avec le message `promotion bac 2019`, le mot-clé `CHAISE` et cette matrice `M1` :

| | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| **A** | c | 1 | o | f | w | j |
| **B** | y | m | t | 5 | b | 4 |
| **C** | i | 7 | a | 2 | 8 | s |
| **D** | p | 3 | 0 | q | h | x |
| **E** | k | e | u | l | 6 | d |
| **F** | v | r | g | z | n | 9 |

<details>
<summary>Correction</summary>

La division entière évite beaucoup de boucles. Si les 36 caractères de `M1` sont écrits à la suite, celui de
la position `p` est sur la ligne `p Div 6` et la colonne `p Mod 6`. La même formule place le caractère `k`
du message dans `M2`, avec une ligne de décalage pour le mot-clé.

Le tri est un tri par sélection de la première ligne. La différence : quand on permute deux lettres, on
permute les 7 cases de leurs colonnes.

```algo
Mat = Tableau de 7 lignes * 6 colonnes Caractère

Fonction Coder(msg : Chaîne, M1 : Chaîne) : Chaîne
res : Chaîne
i, p : Entier
Début
    res ← ""
    Pour i de 0 à Long(msg) - 1 Faire
        Si msg[i] = " " Alors
            res ← res + " "
        Sinon
            p ← Pos(msg[i], M1)
            res ← res + Chr(Ord("A") + p Div 6) + Chr(Ord("A") + p Mod 6)
        Fin Si
    Fin Pour
    Retourner res
Fin

Procédure Remplir(@M2 : Mat, cle : Chaîne, msgi : Chaîne)
k : Entier
Début
    Pour k de 0 à 5 Faire
        M2[0, k] ← cle[k]
    Fin Pour
    Pour k de 0 à 35 Faire
        Si k < Long(msgi) Alors
            M2[1 + k Div 6, k Mod 6] ← msgi[k]
        Sinon
            M2[1 + k Div 6, k Mod 6] ← " "
        Fin Si
    Fin Pour
Fin

Procédure Permuter_colonnes(@M2 : Mat, a : Entier, b : Entier)
i : Entier
temp : Caractère
Début
    Pour i de 0 à 6 Faire
        temp ← M2[i, a]
        M2[i, a] ← M2[i, b]
        M2[i, b] ← temp
    Fin Pour
Fin

Procédure Trier_colonnes(@M2 : Mat)
i, j, min : Entier
Début
    Pour i de 0 à 4 Faire
        min ← i
        Pour j de i + 1 à 5 Faire
            Si M2[0, j] < M2[0, min] Alors
                min ← j
            Fin Si
        Fin Pour
        Permuter_colonnes(M2, i, min)
    Fin Pour
Fin

Fonction Concatener(M2 : Mat) : Chaîne
res : Chaîne
i, j : Entier
Début
    res ← ""
    Pour j de 0 à 5 Faire
        Pour i de 1 à 6 Faire
            res ← res + M2[i, j]
        Fin Pour
    Fin Pour
    Retourner res
Fin

Algorithme Mot_cle
M1, msgi : Chaîne
M2 : Mat
Début
    M1 ← "c1ofwj" + "ymt5b4" + "i7a28s" + "p30qhx" + "keul6d" + "vrgzn9"
    msgi ← Coder("promotion bac 2019", M1)
    Écrire("[", msgi, "]")
    Remplir(M2, "CHAISE", msgi)
    Trier_colonnes(M2)
    Écrire("[", Concatener(M2), "]")
Fin
```

```text
[DAFBACBBACBCCAACFE BECCAA CDDCABFF]
[FAAECFDBC AACCEAC ABAB BBCCCDFABFCD ]
```

</details>
