from collections import deque
from math import prod

with open("input.txt", "r", encoding="utf-8") as fichier:
    # Une ligne vide sépare deux cartes. Elle correspond à deux sauts de ligne consécutifs dans le texte du fichier.
    regions = fichier.read().strip().split("\n\n")

# En partie 1, on cherche le plus court chemin de chaque robot ;
# en partie 2, on cherche la plus courte suite d’instructions commune au groupe.

# Un déplacement est représenté par (variation de ligne, variation de colonne).
# Dans l'ordre : haut, bas, gauche, droite.
DEPLACEMENTS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def calculer_distances(cases, depart):
    """Calcule le nombre minimal de déplacements vers chaque case accessible."""

    # Ce dictionnaire joue deux rôles :
    # - mémoriser la distance minimale depuis le départ ;
    # - repérer les cases déjà découvertes.
    # Le robot est déjà sur sa case de départ, à 0 déplacement.
    distances = {depart: 0}

    # Le parcours en largeur utilise une file FIFO : la première case ajoutée est la première retirée.
    file = deque([depart])

    while file:
        # On retire la plus ancienne case ajoutée à la file.
        ligne, colonne = file.popleft()

        for dl, dc in DEPLACEMENTS:
            voisin = (ligne + dl, colonne + dc)

            # Le dictionnaire cases contient seulement les positions accessibles.
            # On ignore donc les cristaux, les positions hors de la carte et les cases déjà découvertes.
            if voisin in cases and voisin not in distances:
                # Atteindre ce voisin coûte un déplacement de plus.
                # Le BFS explore par distance croissante : la première distance enregistrée pour ce voisin est la plus courte.
                distances[voisin] = distances[(ligne, colonne)] + 1

                # On a déjà marqué le voisin dans distances.
                # Il ne pourra donc pas être ajouté une seconde fois.
                file.append(voisin)

    return distances

def minimum_region(region):
    """Calcule le minimum pour une région aux zones indépendantes."""

    cases = {} # cases associe chaque position accessible à son symbole.
    robots = [] # robots contient les positions de départ des robots de la région.

    for ligne, texte in enumerate(region.splitlines()):
        for colonne, symbole in enumerate(texte):
            # Un chemin, un départ de robot et un abri sont accessibles.
            if symbole in ".@S":
                position = (ligne, colonne)
                cases[position] = symbole

                if symbole == "@":
                    robots.append(position)

    total = 0

    for robot in robots:
        # On explore toute la zone accessible depuis ce robot, même après avoir trouvé un abri, pour vérifier la structure de la zone.
        distances = calculer_distances(cases, robot)
        nombre_robots = 0
        abris = []

        # Les clés de distances sont toutes les positions atteignables.
        for position in distances:
            if cases[position] == "@":
                # Ce compteur inclut le robot qui sert de point de départ.
                nombre_robots += 1
            elif cases[position] == "S":
                abris.append(position)

        # Cette version traite les zones avec exactement un robot et un abri.
        # Si la structure est différente, on indique où le cas se présente.
        if nombre_robots != 1 or len(abris) != 1:
            raise ValueError(
                f"Zone du robot {robot} : "
                f"{nombre_robots} robot(s), {len(abris)} abri(s)."
            )

        # Le robot est seul dans sa zone. Il peut suivre son plus court chemin jusqu'à l'abri sans rencontrer un autre robot.
        total += distances[abris[0]]

    return total


# On additionne les déplacements des robots à l'intérieur de chaque région.
minimums = [minimum_region(region) for region in regions]

print("Minimums par région :", minimums)
print("Partie 1 :", prod(minimums))

def appliquer_instruction(cases, etat, deplacement):
    """Renvoie les positions des robots après une instruction diffusée."""
    dl, dc = deplacement
    nouvelles_positions = []

    for ligne, colonne in etat:
        destination = (ligne + dl, colonne + dc)

        # Chaque robot essaie de suivre la même instruction.
        # Si la destination est un mur ou hors de la carte, il reste en place.
        # Un robot peut quitter un abri si sa destination est accessible.
        if destination in cases:
            nouvelles_positions.append(destination)
        else:
            nouvelles_positions.append((ligne, colonne))

    # Un tuple peut être stocké dans un ensemble.
    # On conserve l'ordre des robots d'un état à l'autre.
    return tuple(nouvelles_positions)


def minimum_region_diffusion(region):
    """Calcule le nombre minimal d'instructions diffusées à une région."""
    cases = set()
    robots = []
    abris = set()

    for ligne, texte in enumerate(region.splitlines()):
        for colonne, symbole in enumerate(texte):
            position = (ligne, colonne)

            # Les départs et les abris sont accessibles comme les chemins.
            if symbole in ".@S":
                cases.add(position)

            if symbole == "@":
                robots.append(position)
            elif symbole == "S":
                abris.add(position)

    # La file contient des couples (état, nombre d'instructions).
    # Au départ, aucun ordre n'a encore été envoyé.
    etat_initial = tuple(robots)
    file = deque([(etat_initial, 0)])
    visites = {etat_initial}

    while file:
        etat, nombre_instructions = file.popleft()

        # Le but est atteint si tous les robots sont à l'abri
        # dans cette même configuration.
        if all(position in abris for position in etat):
            return nombre_instructions

        for deplacement in DEPLACEMENTS:
            nouvel_etat = appliquer_instruction(cases, etat, deplacement)

            # Deux suites d'instructions peuvent mener au même état.
            # On le marque dès son ajout à la file pour ne l'explorer qu'une fois.
            # Si tous les robots sont bloqués, l'état est déjà dans visites.
            if nouvel_etat not in visites:
                visites.add(nouvel_etat)
                file.append((nouvel_etat, nombre_instructions + 1))

    raise ValueError("Aucune suite d'instructions ne met tous les robots à l'abri.")


minimums_diffusion = [
    minimum_region_diffusion(region) for region in regions
]

print("Minimums par région en diffusion :", minimums_diffusion)
print("Partie 2 :", prod(minimums_diffusion))