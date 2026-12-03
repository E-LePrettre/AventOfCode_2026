with open("input.txt", "r") as f:
    L = [list(ligne.strip()) for ligne in f]

def compter_carres(L):
    nb_lignes = len(L)
    nb_colonnes = len(L[0])
    cpt = 0

    # parcours de la matrice
    for i in range(nb_lignes):
        for j in range(nb_colonnes):

            # si on tombe sur un arbre
            if L[i][j] == "#":

                # on va faire varier la taille du carré
                # sans sortir de la grille

                # calcul de la taille max du carré
                d_max = min(nb_lignes - 1 - i,
                            nb_colonnes - 1 - j)

                for m in range(1, d_max + 1):
                    if (L[i][j+m] == "#" and
                        L[i+m][j] == "#" and
                        L[i+m][j+m] == "#"):
                        cpt += 1

    return cpt



print("Partie 1 : ", compter_carres(L))




def construire_ensemble_arbres(L):
    # Construire l'ensemble des coordonnées des arbres
    arbres = set()

    for i in range(len(L)):
        for j in range(len(L[0])):
            if L[i][j] == "#":
                arbres.add((i, j))

    return arbres

def compter_carres_rotation(arbres):
    cpt = 0

    # Choisir deux arbres formant potentiellement
    # un côté du carré
    for A in arbres:
        for B in arbres:
            if A != B:
                # Calcul des coordonnées du vecteur
                # allant de A vers B
                di = B[0] - A[0]
                dj = B[1] - A[1]

                # Calcul des coordonnées des 2 autres sommets
                # grâce à une rotation de 90°
                C = (A[0] + dj, A[1] - di)
                D = (B[0] + dj, B[1] - di)

                # Si C et D appartiennent à l'ensemble,
                # incrémenter le compteur
                if C in arbres and D in arbres:
                    cpt += 1

    # Chaque carré est comptabilisé 4 fois
    return cpt // 4

# Partie 2
arbres = construire_ensemble_arbres(L)
print("Partie 2 :", compter_carres_rotation(arbres))