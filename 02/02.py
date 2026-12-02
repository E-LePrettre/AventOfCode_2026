with open("input.txt", "r") as f:
    L = list(f.read().strip())


# indices des couleurs
dico = {
    "r": 0,
    "o": 1,
    "y": 2,
    "g": 3,
    "b": 4,
    "v": 5
}

L.insert(0, "r")

# indices cycliques des couleurs
def distance_couleur(depart, arrivee):
    distance = (dico[arrivee] - dico[depart]) % 6
    if distance == 0:
        distance = 6
    return distance

def parcours_couleur(L):
    total = 0
    for i in range(len(L) - 1):
        # print(distance_couleur(L[i], L[i + 1]))
        total += distance_couleur(L[i], L[i + 1])
    return total

print(parcours_couleur(L))

# construction du dictionnaire d'occurrences
dico_occurrences = {}
for elmt in L:
    if elmt not in dico_occurrences:
        dico_occurrences[elmt] = 1
    else:
        dico_occurrences[elmt] += 1
#comme le robot part forcément du rouge, on retire une unité au rouge dans les occurrences
dico_occurrences["r"] -= 1

# print(dico_occurrences)


def distance_maximale(dico_occurrences):

    depart = "r"
    total = 0

    # Tant que les valeurs du dictionnaire ne sont pas toutes nulles
    while sum(dico_occurrences.values()) > 0:

        # Trouver la couleur d'arrivée avec la plus grande distance
        maximum = 0
        meilleure_couleur = None

        for couleur in dico_occurrences:
            if dico_occurrences[couleur] > 0:

                # Calculer la distance
                distance = distance_couleur(depart, couleur)

                # Comparer la distance au maximum
                if distance > maximum:
                    maximum = distance

                    # Mémoriser la meilleure couleur
                    meilleure_couleur = couleur

        # Ajouter la distance parcourue
        total += maximum

        # Utiliser une instruction de cette couleur
        dico_occurrences[meilleure_couleur] -= 1

        # Actualiser la position du robot
        depart = meilleure_couleur

    return total

print(distance_maximale(dico_occurrences))
