
import argparse
import re
from collections import Counter, deque
from heapq import heapify, heappop, heappush
from pathlib import Path


def lire_salles(texte):
    salles = {}
    motif = r'^Room "([^"\n])":[ \t]*$'
    morceaux = re.split(motif, texte, flags=re.MULTILINE)
    for nom, bloc in zip(morceaux[1::2], morceaux[2::2]):
        recursive, ordinaire = re.split(r"\n[ \t]*\n", bloc.strip())
        salles[nom] = (recursive.splitlines(), ordinaire.splitlines())
    if "T" not in salles:
        raise ValueError('Impossible de trouver la salle Room "T": dans le fichier.')
    return salles


def relier(graphe, a, b, poids):
    """Ajoute une arête dans les deux sens en gardant le meilleur poids."""
    if a != b and (b not in graphe[a] or poids < graphe[a][b]):
        graphe[a][b] = poids
        graphe[b][a] = poids


def salle_ordinaire(grille):
    """Construit le graphe des cases libres et repère les ouvertures."""
    taille = len(grille)
    cases = {}
    for ligne, rang in enumerate(grille):
        for colonne, case in enumerate(rang):
            if case == ".":
                cases[ligne, colonne] = len(cases)

    graphe = [{} for _ in cases]
    for (ligne, colonne), sommet in cases.items():
        for voisin in ((ligne + 1, colonne), (ligne, colonne + 1)):
            if voisin in cases:
                relier(graphe, sommet, cases[voisin], 1)

    nord = {c: s for (l, c), s in cases.items() if l == 0}
    sud = {c: s for (l, c), s in cases.items() if l == taille - 1}
    ouest = {l: s for (l, c), s in cases.items() if c == 0}
    est = {l: s for (l, c), s in cases.items() if c == taille - 1}
    return reduire(graphe, (nord, sud, ouest, est), taille)


def reduire(graphe, bords, taille):
    """Élimine les sommets intérieurs de faible degré par des raccourcis."""
    occurrences = Counter(sommet for bord in bords for sommet in bord.values())
    portes = set(occurrences)
    actifs = [True] * len(graphe)
    candidats = deque(s for s, voisins in enumerate(graphe)
                      if s not in portes and len(voisins) <= 3)

    while candidats:
        sommet = candidats.popleft()
        if not actifs[sommet] or len(graphe[sommet]) > 3:
            continue
        voisins = list(graphe[sommet].items())
        actifs[sommet] = False
        for voisin, _ in voisins:
            del graphe[voisin][sommet]
        graphe[sommet].clear()

        # Tout passage par le sommet supprimé est remplacé par une arête
        # de même coût entre les deux voisins concernés.
        for i, (a, poids_a) in enumerate(voisins):
            for b, poids_b in voisins[i + 1:]:
                relier(graphe, a, b, poids_a + poids_b)
        for voisin, _ in voisins:
            if voisin not in portes and len(graphe[voisin]) <= 3:
                candidats.append(voisin)

    # Une composante avec une seule ouverture vers l’extérieur est un
    # cul-de-sac. Un sommet d’angle peut appartenir à deux côtés.
    visites = set()
    for porte in portes:
        if porte in visites:
            continue
        composante = [porte]
        visites.add(porte)
        nombre_portes = 0
        for sommet in composante:
            nombre_portes += occurrences[sommet]
            for voisin in graphe[sommet]:
                if voisin not in visites:
                    visites.add(voisin)
                    composante.append(voisin)
        if nombre_portes == 1:
            for sommet in composante:
                actifs[sommet] = False

    ancien_vers_nouveau = {
        ancien: nouveau
        for nouveau, ancien in enumerate(s for s in visites if actifs[s])
    }
    # Un résumé est réutilisable. Ses arêtes sont stockées une seule fois.
    aretes = [
        (ancien_vers_nouveau[a], ancien_vers_nouveau[b], poids)
        for a in ancien_vers_nouveau
        for b, poids in graphe[a].items()
        if a < b
    ]
    bords = tuple({position: ancien_vers_nouveau[sommet]
                   for position, sommet in bord.items()
                   if sommet in ancien_vers_nouveau} for bord in bords)
    return taille, len(ancien_vers_nouveau), aretes, bords


def assembler(plan, blocs):
    """Assemble les résumés des blocs voisins suivant le plan récursif."""
    taille_bloc = next(iter(blocs.values()))[0]
    cote_plan = len(plan)
    graphe = []
    bords = ({}, {}, {}, {})
    rang_precedent = []

    for ligne, rang in enumerate(plan):
        rang_courant = []
        for colonne, nom in enumerate(rang):
            _, nombre_sommets, aretes, portes = blocs[nom]
            decalage = len(graphe)
            graphe.extend({} for _ in range(nombre_sommets))
            for a, b, poids in aretes:
                relier(graphe, decalage + a, decalage + b, poids)
            nord, sud, ouest, est = (
                {position: decalage + sommet for position, sommet in bord.items()}
                for bord in portes
            )
            if ligne > 0:
                sud_voisin = rang_precedent[colonne]
                for position in nord.keys() & sud_voisin.keys():
                    relier(graphe, nord[position], sud_voisin[position], 1)
            if colonne > 0:
                for position in ouest.keys() & est_voisin.keys():
                    relier(graphe, ouest[position], est_voisin[position], 1)
            rang_courant.append(sud)
            est_voisin = est

            for exterieur, bord, numero, origine in (
                (ligne == 0, nord, 0, colonne),
                (ligne == cote_plan - 1, sud, 1, colonne),
                (colonne == 0, ouest, 2, ligne),
                (colonne == cote_plan - 1, est, 3, ligne),
            ):
                if exterieur:
                    bords[numero].update(
                        (origine * taille_bloc + position, sommet)
                        for position, sommet in bord.items()
                    )
        rang_precedent = rang_courant
    return graphe, bords, cote_plan * taille_bloc


def dijkstra(graphe, departs, arrivees):
    """Calcule le plus court chemin entre deux ensembles de sommets."""
    distances = {sommet: 0 for sommet in departs}
    file = [(0, sommet) for sommet in distances]
    heapify(file)
    while file:
        distance, sommet = heappop(file)
        if distance != distances[sommet]:
            continue
        if sommet in arrivees:
            return distance
        for voisin, poids in graphe[sommet].items():
            nouvelle = distance + poids
            if voisin not in distances or nouvelle < distances[voisin]:
                distances[voisin] = nouvelle
                heappush(file, (nouvelle, voisin))
    return None


def resoudre(salles, expansions=8):
    blocs = {nom: salle_ordinaire(ordinaire)
             for nom, (_, ordinaire) in salles.items()}
    for _ in range(expansions):
        blocs = {
            nom: reduire(*assembler(recursive, blocs))
            for nom, (recursive, _) in salles.items()
        }

    # La grille récursive initiale de T compte comme un assemblage
    # supplémentaire, même si le nombre d'expansions demandé vaut zéro.
    graphe, (_, _, ouest, est), _ = assembler(salles["T"][0], blocs)
    return dijkstra(graphe, ouest.values(), set(est.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fichier", nargs="?", default="input.txt")
    parser.add_argument("--expansions", type=int, default=8)
    options = parser.parse_args()
    if options.expansions < 0:
        parser.error("--expansions doit être positif ou nul.")
    salles = lire_salles(Path(options.fichier).read_text(encoding="utf-8-sig"))
    resultat = resoudre(salles, options.expansions)
    if resultat is None:
        print("Aucun chemin entre les deux bords.")
    else:
        print(f"Partie 1 : {resultat}")



main()