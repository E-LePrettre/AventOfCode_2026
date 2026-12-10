with open("input.txt", encoding="utf-8") as fichier:
    grille = [list(ligne) for ligne in fichier.read().splitlines()]

# Chaque direction est représentée par un numéro.
# 0 = haut, 1 = droite, 2 = bas, 3 = gauche
# Chaque couple indique le déplacement (ligne, colonne).
DEPLACEMENTS = [(-1, 0), (0, 1), (1, 0), (0, -1)]

# Pour chaque forme, on stocke l'ensemble des directions dans lesquelles elle se connecte à une autre case.
# Par exemple, F est ouvert à droite (1) et en bas (2).
# Un obstacle possède un ensemble vide, car il n'a aucune ouverture.
CONNEXIONS = {
    "|": {0, 2},
    "-": {1, 3},
    "F": {1, 2},
    "7": {2, 3},
    "L": {0, 1},
    "J": {0, 3},
    "#": set(),
}

# Temps d'impression de base de chaque piste, en microsecondes.
TEMPS_DE_BASE = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def formes_possibles(grille, ligne, colonne):
    """Renvoie les formes compatibles avec les quatre voisins de la case."""
    hauteur = len(grille)
    largeur = len(grille[0])

    # list(dictionnaire) donne la liste de ses clés.
    # Au départ, les six formes de piste sont donc candidates.
    candidates = list(TEMPS_DE_BASE)

    # enumerate fournit à la fois le numéro de la direction et le déplacement (dl, dc) correspondant.
    for direction, (dl, dc) in enumerate(DEPLACEMENTS):
        lv = ligne + dl
        cv = colonne + dc

        # Hors de la grille, on utilise "#" pour interdire une connexion dans cette direction.
        voisin = "#"
        if 0 <= lv < hauteur and 0 <= cv < largeur:
            voisin = grille[lv][cv]

        # Si ce voisin est encore abîmé, on ignore s'il s'ouvre vers notre case. On garde les candidates pour cette direction.
        if voisin == ".":
            continue

        # Les directions sont numérotées dans le sens horaire.
        # Ajouter 2 revient à faire un demi-tour. Le modulo 4 ramène le résultat entre 0 et 3.
        # Exemple : le voisin de droite (1) doit s'ouvrir à gauche (3).
        opposee = (direction + 2) % 4
        ouverture_requise = opposee in CONNEXIONS[voisin]

        # On compare deux booléens pour chaque forme candidate.
        # True == True : la forme et le voisin s'ouvrent l'un vers l'autre.
        # False == False : les deux côtés sont fermés, ce qui convient aussi.
        # Si les booléens diffèrent, on élimine la forme.
        candidates = [
            forme
            for forme in candidates
            if (direction in CONNEXIONS[forme]) == ouverture_requise
        ]

    return candidates


def reparer(grille):
    """Complète directement la grille avec les formes que l'on peut déduire."""
    # Cette valeur initiale permet d'effectuer le premier parcours.
    modification = True

    while modification:
        # On repart de False à chaque passage. Si aucune piste n'est trouvée pendant ce parcours, la boucle s'arrête.
        modification = False

        for ligne, cases in enumerate(grille):
            for colonne, case in enumerate(cases):
                # On cherche une forme uniquement pour les cases abîmées.
                if case != ".":
                    continue

                candidates = formes_possibles(grille, ligne, colonne)

                # On répare la case seulement si une forme unique convient.
                if len(candidates) == 1:
                    grille[ligne][colonne] = candidates[0]

                    # La nouvelle piste peut aider à résoudre d'autres cases.
                    # Un nouveau passage permettra de revoir les cases parcourues avant cette réparation.
                    modification = True


def calculer_temps(grille):
    """Additionne le temps d'impression de toutes les pistes connues."""
    total = 0

    for ligne, cases in enumerate(grille):
        for colonne, case in enumerate(cases):
            # Seules les six formes de piste ont un temps de base Les obstacles et les cases encore abîmées sont ignorés.
            if case in TEMPS_DE_BASE:
                # Les indices commencent à 0. Le coin supérieur gauchea donc un facteur de 1. Chaque ligne ajoute 1 et chaque colonne ajoute 1000.
                facteur = 1 + ligne + 1000 * colonne
                total += TEMPS_DE_BASE[case] * facteur

    return total


# On répare d'abord la grille, puis on calcule le coût des pistes d'origine et de celles que l'on vient de déduire.
reparer(grille)
print("Partie 1 :", calculer_temps(grille))

def contient_boucle_partielle(grille, nombre_pistes):
    """Détecte une boucle fermée qui laisse des cases de piste à l'extérieur."""
    visitees = set()

    for ligne, cases in enumerate(grille):
        for colonne, case in enumerate(cases):
            depart = (ligne, colonne)

            # On démarre le parcours depuis une piste connue et inexplorée.
            if case in (".", "#") or depart in visitees:
                continue

            pile = [depart]
            visitees.add(depart)
            taille = 0
            ouverte = False

            # On suit les connexions du groupe de pistes connu.
            while pile:
                l, c = pile.pop()
                taille += 1

                for direction in CONNEXIONS[grille[l][c]]:
                    dl, dc = DEPLACEMENTS[direction]
                    voisin = (l + dl, c + dc)
                    lv, cv = voisin

                    if grille[lv][cv] == ".":
                        # Une piste du groupe débouche sur une case à réparer.
                        # Le groupe peut encore être prolongé de ce côté.
                        ouverte = True
                    elif voisin not in visitees:
                        visitees.add(voisin)
                        pile.append(voisin)

            if not ouverte and taille < nombre_pistes:
                return True

    return False


def resoudre(grille, nombre_pistes):
    """Renvoie une grille qui forme une boucle unique, ou None en cas d'échec."""
    while True:
        modification = False
        choix = None

        for ligne, cases in enumerate(grille):
            for colonne, case in enumerate(cases):
                if case != ".":
                    continue

                candidates = formes_possibles(grille, ligne, colonne)

                if not candidates:
                    return None

                if len(candidates) == 1:
                    grille[ligne][colonne] = candidates[0]
                    modification = True
                elif choix is None or len(candidates) < len(choix[2]):
                    choix = (ligne, colonne, candidates)

        # Après un passage sans réparation, toutes les listes de candidates ont été calculées à partir de la même grille.
        if not modification:
            break

    if contient_boucle_partielle(grille, nombre_pistes):
        return None

    # Il ne reste aucun ".". Toutes les pistes ont deux connexions compatibles et aucune boucle ne laisse de piste à l'extérieur.
    if choix is None:
        return grille

    ligne, colonne, candidates = choix

    for forme in candidates:
        # On copie chaque ligne afin que les réparations d'un essai ne se répercutent pas sur les autres essais.
        essai = [cases.copy() for cases in grille]
        essai[ligne][colonne] = forme

        solution = resoudre(essai, nombre_pistes)
        if solution is not None:
            return solution

    return None

# Chaque case autre qu'un obstacle doit appartenir à la boucle finale.
nombre_pistes = sum(case != "#" for cases in grille for case in cases)

solution = resoudre(grille, nombre_pistes)

if solution is None:
    print("Partie 2 : aucune réparation possible")
else:
    print("Partie 2 :", calculer_temps(solution)) # c'est très long,!!