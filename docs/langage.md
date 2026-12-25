# Le langage

- [Structure d'un algorithme](#structure-dun-algorithme)
- [Variables et types](#variables-et-types)
- [Opérations](#opérations)
- [Conditions](#conditions)
- [Boucles](#boucles)
- [Fonctions et procédures](#fonctions-et-procédures)
- [Tableaux et matrices](#tableaux-et-matrices)
- [Nouveaux types et enregistrements](#nouveaux-types-et-enregistrements)
- [Fichiers](#fichiers)
- [Comprendre une erreur](#comprendre-une-erreur)
- [Limites connues](#limites-connues)

Un programme est une suite d'instructions, exécutées de haut en bas. Le texte qui suit un `#` est un
commentaire.

Les mots du langage et les fonctions prédéfinies s'écrivent avec ou sans majuscules, accents, `_` et
espaces : `Fin Si`, `FinSi` et `fin_si` sont le même mot. Les noms de vos variables, eux, tiennent
compte des majuscules : `N` et `n` sont deux variables.

Certains symboles ne sont pas sur le clavier. Vous pouvez les écrire autrement :

| Symbole | Au clavier |
|---|---|
| ← | <- |
| ≠ | != ou <> |
| ≤ | <= |
| ≥ | >= |
| ∈ | Appartient ou Dans |

## Structure d'un algorithme

```algo
Algorithme Cercle
r, surface : Réel
Début
    r ← 2
    surface ← pi * r * r
    Écrire("Surface : ", Arrondi(surface))
Fin
```

```text
Surface : 13
```

Entre le nom et `Début`, déclarez les variables, une ligne par type. La déclaration est facultative.
Pour un petit essai, on peut aussi écrire les instructions seules, sans `Algorithme`, `Début` ni `Fin`,
comme dans la plupart des exemples de cette page.

## Variables et types

`←` donne une valeur à une variable. Une variable qui n'est pas déclarée est créée
à la première affectation.

```algo
age ← 17                 # entier
moyenne ← 15.5           # réel
nom ← "Amine"            # chaîne, entre "..." ou '...'
admis ← moyenne ≥ 10     # booléen : vrai ou faux
Écrire(nom, " ", age, " ", moyenne, " ", admis)
```

```text
Amine 17 15.5 vrai
```

Les types servent à déclarer les variables et les paramètres :

| Type | Contenu |
|---|---|
| `Entier` | nombre entier |
| `Réel` | nombre entier ou à virgule (écrite avec un point) |
| `Chaîne`, `Chaîne de caractères`, `Caractère` | texte |
| `Booléen` | `vrai` ou `faux` |
| `Tableau`, `Tab`, `Tableau de 100 Entier` | suite de cases |
| `Matrice`, `Mat`, `Tableau de 3 lignes * 4 colonnes Entier` | cases rangées en lignes et colonnes |
| `Texte` | [fichier](#fichiers) texte |
| `Fichier de Entier` | [fichier](#fichiers) de données |

`nulle` est la valeur d'une case qui n'a pas encore été remplie. Une case déclarée `Chaîne` contient
d'abord la chaîne vide `""`. `pi` est prédéfinie.

## Opérations

| Opération | Sens | Exemple | Résultat |
|---|---|---|---|
| `+` `-` `*` | addition, soustraction, multiplication | `2 + 3 * 4` | `14` |
| `/` | division réelle | `7 / 2` | `3.5` |
| `Div` | quotient entier | `7 Div 2` | `3` |
| `Mod` | reste de la division | `7 Mod 2` | `1` |
| `^` ou `**` | puissance | `2 ^ 10` | `1024` |
| `+` entre chaînes | concaténation | `"ab" + "cd"` | `abcd` |
| `=` `≠` | égal, différent | `3 ≠ 4` | `vrai` |
| `<` `≤` `>` `≥` | comparaison de deux nombres ou de deux chaînes | `3 ≥ 4` | `faux` |
| `∈` | appartient à un intervalle ou à un ensemble | `3 ∈ [1..9]` | `vrai` |
| | | `"b" ∈ {"a", "c"}` | `faux` |
| `Et` `Ou` | et, ou logiques | `3 > 1 Et 3 < 2` | `faux` |
| `Non` | contraire | `Non (3 > 1)` | `faux` |

`^` passe en premier : `-2 ^ 2` vaut `-4`. `*`, `/`, `Div` et `Mod` passent avant `+` et `-`, puis viennent les comparaisons, puis `Non`, puis `Et`, puis `Ou`.
Les parenthèses changent cet ordre.

On ne peut pas ajouter un nombre à une chaîne. Utilisez `Convch`, ou donnez plusieurs valeurs à `Écrire` :

```algo
age ← 17
Écrire("Age : " + Convch(age))
Écrire("Age : ", age)
```

```text
Age : 17
Age : 17
```

## Conditions

```algo
note ← 13
Si note ≥ 16 Alors
    Écrire("Très bien")
Sinon Si note ≥ 10 Alors
    Écrire("Admis")
Sinon
    Écrire("Refusé")
Fin Si
```

```text
Admis
```

`Sinon Si` et `Sinon` sont facultatifs. On peut écrire plusieurs `Sinon Si`.

La condition est une comparaison ou toute autre expression qui vaut `vrai` ou `faux` :

```algo
texte ← "12"
Si Estnum(texte) Alors
    Écrire(Valeur(texte) * 2)
Fin Si
```

```text
24
```

Avec `Et` et `Ou`, la partie droite n'est pas calculée quand la partie gauche suffit.

### Selon

`Selon` compare une valeur à plusieurs cas. Un cas contient une valeur, une liste ou un intervalle.
Seul le premier cas qui convient est exécuté. `Sinon`, qu'on peut aussi écrire `Autres :`, est facultatif. Écrivez chaque cas sur sa propre ligne.

```algo
mois ← 7
Selon mois
    2 : Écrire("28 ou 29 jours")
    4, 6, 9, 11 : Écrire("30 jours")
    1 .. 12 : Écrire("31 jours")
    Sinon Écrire("Mois invalide")
Fin Selon
```

```text
31 jours
```

## Boucles

### Pour

À utiliser quand le nombre de répétitions est connu. Les deux bornes sont comprises. Le pas s'écrit
`Pas -5`, `Pas = -5` ou `(Pas = -5)`.

```algo
Pour i de 1 à 3 Faire
    Écrire(i)
Fin Pour

Pour i de 10 à 0 Pas -5 Faire
    Écrire(i)
Fin Pour
```

```text
1
2
3
10
5
0
```

### Tant que

La condition est testée avant chaque tour. La boucle peut donc ne jamais s'exécuter.

```algo
n ← 20
Tant que n > 1 Faire
    n ← n Div 2
    Écrire(n)
Fin Tant que
```

```text
10
5
2
1
```

### Répéter

La condition est testée après chaque tour. La boucle s'exécute donc au moins une fois. C'est la boucle
habituelle pour contrôler une saisie :

```algo
Répéter
    Écrire("Donner n (entre 1 et 9) : ")
    Lire(n)
Jusqu'à n ∈ [1..9]
```

## Fonctions et procédures

Une fonction renvoie un résultat avec `Retourner`. Le type du résultat s'écrit après les paramètres.

```algo
Fonction maximum(a, b : Entier) : Entier
Début
    Si a > b Alors
        Retourner a
    Fin Si
    Retourner b
Fin

Écrire(maximum(4, 9))
```

```text
9
```

Une procédure effectue une action et ne renvoie rien.

```algo
Procédure saluer(nom : Chaîne)
Début
    Écrire("Bonjour ", nom)
Fin

saluer("Amine")
```

```text
Bonjour Amine
```

Les fonctions et les procédures s'écrivent avant ou après l'algorithme principal. Elles peuvent
s'appeler elles-mêmes (récursivité). Leurs variables locales se déclarent avant `Début`.

### Passage par valeur et par adresse

Une fonction travaille sur une copie de ses paramètres : elle ne change pas les variables de celui qui
l'appelle. Ajoutez `@` devant chaque paramètre dont la valeur finale doit être rendue :

```algo
Procédure permuter(@a : Entier, @b : Entier)
Début
    temp ← a
    a ← b
    b ← temp
Fin

x ← 1
y ← 2
permuter(x, y)
Écrire(x, " ", y)
```

```text
2 1
```

Les cases d'un tableau ou d'une matrice sont toujours partagées : `@` n'est pas nécessaire. Un
enregistrement est copié, comme un nombre.

## Tableaux et matrices

La première case porte le numéro 0. `T[i]` désigne une case d'un tableau, et `M[i, j]` la case de la
ligne `i` et de la colonne `j` d'une matrice.

Un tableau est créé par sa déclaration, ou quand on le donne pour la première fois à une fonction ou à
une procédure qui attend un `Tableau`. Il s'agrandit tout seul.

```algo
Procédure remplir(T : Tableau, n : Entier)
Début
    Pour i de 0 à n - 1 Faire
        T[i] ← i * i
    Fin Pour
Fin

Procédure afficher(T : Tableau, n : Entier)
Début
    Pour i de 0 à n - 1 Faire
        Écrire("T[", i, "] = ", T[i])
    Fin Pour
Fin

remplir(carres, 3)
afficher(carres, 3)
```

```text
T[0] = 0
T[1] = 1
T[2] = 4
```

Une matrice s'utilise de la même façon :

```algo
Procédure identite(M : Matrice, n : Entier)
Début
    Pour i de 0 à n - 1 Faire
        Pour j de 0 à n - 1 Faire
            Si i = j Alors
                M[i, j] ← 1
            Sinon
                M[i, j] ← 0
            Fin Si
        Fin Pour
    Fin Pour
Fin

identite(M, 2)
Écrire(M)
```

```text
[[1, 0], [0, 1]]
```

`ch[i]` désigne de la même façon un caractère d'une chaîne, mais on ne peut pas le modifier.

## Nouveaux types et enregistrements

Les nouveaux types se définissent avec `=`, avant leur première utilisation. Un enregistrement regroupe
plusieurs valeurs, ses champs : `e.nom` désigne le champ `nom` de `e`.

```algo
Eleve = Enregistrement
    nom : Chaîne
    moyenne : Réel
Fin
Tab = Tableau de 30 Eleve

Algorithme Classe
T : Tab
Début
    T[0].nom ← "Amine"
    T[0].moyenne ← 12.5
    T[1] ← T[0]
    T[1].nom ← "Ines"
    Écrire(T[0].nom, " et ", T[1].nom, " : ", T[1].moyenne)
Fin
```

```text
Amine et Ines : 12.5
```

`T[1] ← T[0]` copie l'enregistrement : changer l'un ne change pas l'autre. On ne peut pas afficher un
enregistrement entier, seulement ses champs.

## Fichiers

Un fichier s'utilise en trois temps : `Ouvrir`, lire ou écrire, puis `Fermer`. Le mode indique ce qu'on
va faire :

| Mode | Fichier texte (`Texte`) | Fichier de données (`Fichier de …`) |
|---|---|---|
| lire | **"r"** | **"rb"** |
| écrire, en effaçant l'ancien contenu | **"w"** | **"wb"** |
| ajouter à la fin | **"a"** | **"ab"** |

Un fichier texte contient des lignes :

```algo
Algorithme Noms
F : Texte
ligne : Chaîne
Début
    Ouvrir("Noms.txt", F, "w")
    Écrire_nl(F, "Amine")
    Écrire_nl(F, "Ines")
    Fermer(F)

    Ouvrir("Noms.txt", F, "r")
    Tant que Non Fin_fichier(F) Faire
        Lire_ligne(F, ligne)
        Écrire(ligne)
    Fin Tant que
    Fermer(F)
Fin
```

```text
Amine
Ines
```

Un fichier de données contient des valeurs du même type, souvent des enregistrements. `Écrire(F, e)` en
ajoute une et `Lire(F, e)` lit la suivante :

```algo
F_notes = Fichier de Réel

Algorithme Notes
F : F_notes
note, somme : Réel
Début
    Ouvrir("Notes.dat", F, "wb")
    Écrire(F, 12.5)
    Écrire(F, 15.0)
    Fermer(F)

    somme ← 0
    Ouvrir("Notes.dat", F, "rb")
    Tant que Non Fin_fichier(F) Faire
        Lire(F, note)
        somme ← somme + note
    Fin Tant que
    Fermer(F)
    Écrire(somme)
Fin
```

```text
27.5
```

Le fichier est toujours dans le dossier courant : le dossier écrit dans le chemin est ignoré, et
`"D:\Bac\Notes.dat"` désigne `Notes.dat`. Sur le site, les fichiers sont perdus quand la page est
rechargée ou quand on clique sur « Arrêter ».

## Comprendre une erreur

Algo s'arrête à la première erreur. Il donne la ligne, le problème et, si possible, la solution :

```text
Erreur à la ligne 2 : la variable 'moyene' n'existe pas, vouliez-vous dire 'moyenne' ?

    2 | Écrire(moyene)
```

Quand un bloc n'est pas fermé, la ligne indiquée est celle où il commence. Si la ligne indiquée vous
semble juste, regardez aussi la fin de la ligne précédente.

## Limites connues

- L'indice d'une case ne peut pas dépasser 1000000.
- Le type et la taille déclarés ne sont pas contrôlés : ils donnent seulement la valeur de départ.
- Une fonction ne peut pas s'appeler elle-même trop de fois de suite : de 150 à 500 appels imbriqués sur le
  site selon la fonction, de 500 à 1600 sur un ordinateur. Pour aller plus loin, utilisez une boucle.
- Une chaîne ne peut pas continuer sur la ligne suivante.
- Dans le mode interactif, un nouveau type ne sert que sur la ligne où il est défini.
- Un fichier de données créé par Algo n'est pas lisible par Python avec `pickle`, et inversement.
