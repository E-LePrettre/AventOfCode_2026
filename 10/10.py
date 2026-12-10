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

#print("Minimums par région en diffusion :", minimums_diffusion)
#print("Partie 2 :", prod(minimums_diffusion)) ### trop long

"""Calcule les minimums en mode diffusion pour des zones indépendantes."""

from collections import deque
from heapq import heappop, heappush
from itertools import combinations, product
from math import prod
from pathlib import Path
import sys


DEPLACEMENTS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def preparer_region(region):
    """Numérote les cases de chaque zone et prépare les transitions."""
    cases = {}
    for ligne, texte in enumerate(region.splitlines()):
        for colonne, symbole in enumerate(texte):
            if symbole in ".@S":
                cases[(ligne, colonne)] = symbole

    mouvements, predecesseurs, abris = [], [], []

    for depart, symbole in cases.items():
        if symbole != "@":
            continue

        # Le départ porte toujours le numéro 0 dans sa propre zone.
        positions = [depart]
        numeros = {depart: 0}
        for ligne, colonne in positions:
            for dl, dc in DEPLACEMENTS:
                voisin = (ligne + dl, colonne + dc)
                if voisin in cases and voisin not in numeros:
                    numeros[voisin] = len(positions)
                    positions.append(voisin)

        abris_zone = [numeros[p] for p in positions if cases[p] == "S"]
        if len(abris_zone) != 1 or sum(cases[p] == "@" for p in positions) != 1:
            raise ValueError(f"Un robot et un abri attendus dans la zone de {depart}.")

        # Une transition bloquée renvoie le numéro de la case actuelle.
        # On calcule aussi les transitions inverses pour le BFS depuis l'abri.
        transitions = []
        inverses = [[[] for _ in DEPLACEMENTS] for _ in positions]
        for numero, (ligne, colonne) in enumerate(positions):
            destinations = [
                numeros.get((ligne + dl, colonne + dc), numero)
                for dl, dc in DEPLACEMENTS
            ]
            transitions.append(destinations)
            for direction, destination in enumerate(destinations):
                inverses[destination][direction].append(numero)

        mouvements.append(transitions)
        predecesseurs.append(inverses)
        abris.append(abris_zone[0])

    return mouvements, predecesseurs, tuple(abris)


def distances_vers_abris(predecesseurs, abris, robots, depart=None):
    """Calcule par BFS inversé les distances pour un sous-groupe."""
    but = tuple(abris[i] for i in robots)
    distances = {but: 0}
    file = deque([but])

    while file:
        etat = file.popleft()
        if etat == depart:
            return distances

        for direction in range(len(DEPLACEMENTS)):
            # Quels états peuvent produire cet état avec le même ordre ?
            origines = [
                predecesseurs[i][position][direction]
                for i, position in zip(robots, etat)
            ]
            for precedent in product(*origines):
                if precedent not in distances:
                    distances[precedent] = distances[etat] + 1
                    file.append(precedent)

    return distances


def borne_restante(etat, tables):
    """Prend le plus grand minimum parmi les sous-groupes de robots."""
    borne = 0
    for robots, distances in tables:
        sous_etat = tuple(etat[i] for i in robots)
        minimum = distances.get(sous_etat)
        if minimum is None:
            # Ce sous-groupe ne peut pas atteindre ses abris depuis cet état.
            return None
        borne = max(borne, minimum)
    return borne


def minimum_region_diffusion(region):
    mouvements, predecesseurs, abris = preparer_region(region)
    nombre_robots = len(abris)
    depart = (0,) * nombre_robots

    if nombre_robots <= 2:
        # Pour un ou deux robots, le BFS inversé résout directement le groupe.
        distances = distances_vers_abris(
            predecesseurs, abris, range(nombre_robots), depart
        )
        if depart in distances:
            return distances[depart]
        raise ValueError("Aucune suite d'ordres ne met tous les robots à l'abri.")

    # Les paires donnent une borne. Pour un grand groupe de petites zones,
    # les triplets donnent une borne plus précise à un coût raisonnable.
    sous_groupes = list(combinations(range(nombre_robots), 2))
    if nombre_robots > 5 and max(map(len, mouvements)) <= 31:
        sous_groupes.extend(combinations(range(nombre_robots), 3))

    tables = [
        (robots, distances_vers_abris(predecesseurs, abris, robots))
        for robots in sous_groupes
    ]

    estimation = borne_restante(depart, tables)
    if estimation is None:
        raise ValueError("Aucune suite d'ordres ne met tous les robots à l'abri.")

    # A* donne la priorité à g + h : ordres envoyés + borne restante.
    # À priorité égale, -g favorise les états atteints les plus en profondeur.
    file = [(estimation, 0, depart)]
    meilleurs_couts = {depart: 0}

    while file:
        _, cout_oppose, etat = heappop(file)
        cout = -cout_oppose
        if meilleurs_couts[etat] != cout:
            continue
        if etat == abris:
            return cout

        nouveau_cout = cout + 1
        for direction in range(len(DEPLACEMENTS)):
            suivant = tuple(
                transitions[position][direction]
                for transitions, position in zip(mouvements, etat)
            )
            if nouveau_cout >= meilleurs_couts.get(suivant, float("inf")):
                continue

            estimation = borne_restante(suivant, tables)
            meilleurs_couts[suivant] = nouveau_cout
            if estimation is not None:
                heappush(file, (nouveau_cout + estimation, -nouveau_cout, suivant))

    raise ValueError("Aucune suite d'ordres ne met tous les robots à l'abri.")


if __name__ == "__main__":
    chemin = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("input.txt")
    regions = chemin.read_text(encoding="utf-8").strip().split("\n\n")
    minimums = [minimum_region_diffusion(region) for region in regions]
    print("Minimums par région :", minimums)
    print("Partie 2 :", prod(minimums))
