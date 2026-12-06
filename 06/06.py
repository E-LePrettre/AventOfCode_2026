with open("input.txt", "r") as f:
    L = f.read().splitlines()

graphe = {}

for ligne in L:
    sommet, voisins = ligne.split("-")
    sommet = int(sommet)
    voisins = list(map(int, voisins.split(",")))

    if sommet not in graphe:
        graphe[sommet] = set()

    for voisin in voisins:
        if voisin not in graphe:
            graphe[voisin] = set()

        graphe[sommet].add(voisin)
        graphe[voisin].add(sommet)

# on supprime progressivement les couches extérieures du graphe jusqu'à ce qu'il ne reste qu'une seule lampe= celle du centre
# Identifier toutes les lampes possédant strictement moins de 4 voisins.
# Mémoriser ces lampes dans une liste.
# Supprimer leurs connexions dans le graphe.
# Supprimer ces lampes du dictionnaire.
# Recommencer tant qu'il reste plus d'une lampe.
def trouver_centre(graphe):
    # Copier le graphe pour conserver le graphe initial
    G = {}
    for sommet, voisins in graphe.items():
        G[sommet] = voisins.copy()

    while len(G) > 1:

        # Identifier les sommets de la bordure
        a_supprimer = []

        for sommet, voisins in G.items():
            if len(voisins) < 4:
                a_supprimer.append(sommet)

        # Supprimer les sommets de la bordure
        for sommet in a_supprimer:
            for voisin in G[sommet]:
                G[voisin].remove(sommet)

            del G[sommet]

    # Retourner l'identifiant du dernier sommet
    return list(G.keys())[0]

print("partie 1 : ",trouver_centre(graphe))


#########################################################

# identifier les 4 coins
def trouver_coins(graphe):
    coins = []

    # Parcourir tous les sommets du graphe
    for sommet, voisins in graphe.items():

        # Un coin possède exactement deux voisins
        if len(voisins) == 2:
            coins.append(sommet)

    return coins

# calcul des distances avec un BFS
from collections import deque


def calculer_distances(graphe, depart):

    # Dictionnaire associant chaque sommet
    # à sa distance depuis le sommet de départ
    distances = {depart: 0}

    # Création de la file contenant le sommet de départ
    file = deque([depart])

    # Tant qu'il reste des sommets à explorer
    while len(file) > 0:

        # Récupérer le premier sommet de la file
        sommet = file.popleft()

        # Parcourir tous ses voisins
        for voisin in graphe[sommet]:

            # Vérifier que le voisin n'a pas déjà été visité
            if voisin not in distances:

                # Sa distance est celle du sommet courant + 1
                distances[voisin] = distances[sommet] + 1

                # Ajouter le voisin à la file
                file.append(voisin)

    return distances

# fonction qui associe à chaque lampe ses coordonnées relatives
def reconstruire_grille(graphe):

    # Identifier les quatre coins
    coins = trouver_coins(graphe)

    # Choisir arbitrairement le premier coin A
    A = coins[0]

    # Calculer les distances depuis A
    distances_A = calculer_distances(graphe, A)

    # Rechercher le coin B le plus proche de A
    B = None

    for coin in coins:
        if coin != A:
            if B is None or distances_A[coin] < distances_A[B]:
                B = coin

    # Distance entre deux coins adjacents
    L = distances_A[B]

    # Calculer les distances depuis B
    distances_B = calculer_distances(graphe, B)

    # Dictionnaire des coordonnées relatives des lampes
    coordonnees = {}

    # Calculer les coordonnées de chaque lampe
    for sommet in graphe:

        dA = distances_A[sommet]
        dB = distances_B[sommet]

        # Appliquer les formules obtenues précédemment
        # Grâce aux deux BFS, nous connaissons :
        # - d_A : la distance entre A et P ;
        # - d_B : la distance entre B et P.
        # En utilisant la distance de Manhattan :
        # d_A=x+y
        # d_B=L-x+y
        x = (dA - dB + L) // 2
        y = dA - x

        # Mémoriser les coordonnées de la lampe
        coordonnees[sommet] = (x, y)

    return coordonnees


# Appliquer une transformation géométrique
# parmi les huit orientations possibles
def transformer(x, y, orientation):

    # Identité : aucune transformation
    if orientation == 0:
        return x, y

    # Rotation de 90°
    elif orientation == 1:
        return -y, x

    # Rotation de 180°
    elif orientation == 2:
        return -x, -y

    # Rotation de 270°
    elif orientation == 3:
        return y, -x

    # Symétrie par rapport à l'axe des ordonnées
    elif orientation == 4:
        return -x, y

    # Symétrie par rapport à la droite y = -x
    elif orientation == 5:
        return -y, -x

    # Symétrie par rapport à l'axe des abscisses
    elif orientation == 6:
        return x, -y

    # Symétrie par rapport à la droite y = x
    elif orientation == 7:
        return y, x

# tester successivement les huit orientations possibles.
# Pour chacune d'elles, on effectue une translation pour placer la lampe 1, puis on vérifie les coordonnées des autres lampes de référence.
def orienter_grille(coordonnees, references):

    # Tester les huit orientations possibles
    for orientation in range(8):

        # Récupérer les coordonnées relatives de la lampe 1
        x1, y1 = coordonnees[1]

        # Appliquer la transformation géométrique
        x1, y1 = transformer(x1, y1, orientation)

        # Calculer la translation nécessaire
        # pour placer correctement la lampe 1
        tx = references[1][0] - x1
        ty = references[1][1] - y1

        # On suppose que l'orientation est correcte
        correcte = True

        # Vérifier toutes les lampes de référence
        for lampe, position in references.items():

            # Récupérer les coordonnées relatives
            x, y = coordonnees[lampe]

            # Appliquer la transformation
            x, y = transformer(x, y, orientation)

            # Appliquer la translation
            x = x + tx
            y = y + ty

            # Vérifier les coordonnées obtenues
            if (x, y) != position:

                # L'orientation n'est pas correcte
                correcte = False

                # Inutile de continuer les vérifications
                break

        # Si toutes les références sont respectées
        if correcte:

            # Créer le dictionnaire des coordonnées finales
            resultat = {}

            # Transformer toutes les lampes
            for lampe, (x, y) in coordonnees.items():

                # Appliquer la transformation géométrique
                x, y = transformer(x, y, orientation)

                # Appliquer la translation
                x = x + tx
                y = y + ty

                # Mémoriser les coordonnées définitives
                resultat[lampe] = (x, y)

            return resultat

    # Aucune orientation ne correspond aux références
    raise ValueError("Aucune orientation compatible")

# Coordonnées imposées par l'énoncé
references = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35)
}

# Reconstruction de la grille dans un repère temporaire
coordonnees = reconstruire_grille(graphe)

# Orientation et positionnement de la grille
coordonnees_finales = orienter_grille(
    coordonnees, references
)

# Récupérer les coordonnées de la lampe 2026
x, y = coordonnees_finales[2026]

# Afficher le résultat au format attendu
print(f"partie 2 : {x},{y}")

