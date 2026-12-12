

def trouver_emplacement(instructions, numero_objet):
    """Exécute le programme et renvoie l'emplacement de l'objet."""
    acc = numero_objet

    for ligne in instructions:
        ligne = ligne.strip()
        if not ligne:
            continue

        # On récupère ce qui se trouve à droite du signe "=".
        _, partie_droite = ligne.split("=", 1)

        # Sans " if ", la variable condition est une chaîne vide.
        calcul, _, condition = partie_droite.partition(" if ")

        if condition:
            _, comparaison, seuil = condition.split()
            seuil = int(seuil)

            # Si la condition est fausse, on passe à la ligne suivante.
            if comparaison == "<" and acc >= seuil:
                continue
            if comparaison == ">" and acc <= seuil:
                continue

        premier, _, dernier = calcul.split()

        if premier == "acc":
            acc += int(dernier)
        else:
            acc = int(premier) - acc

    return acc

with open("input.txt", "r", encoding="utf-8") as fichier:
    emplacement = trouver_emplacement(fichier, 2026)

print("Partie 1 :", emplacement)

def condition_respectee(acc, comparaison, seuil):
    """Indique si l'instruction s'exécute pour cette valeur de acc."""
    if comparaison == "<":
        return acc < seuil
    return acc > seuil


def trouver_emplacements(instructions, numero_objet):
    """Renvoie tous les emplacements qui produisent le numéro demandé."""
    valeurs_possibles = {numero_objet}

    for ligne in reversed(instructions):
        _, partie_droite = ligne.split("=", 1)
        calcul, _, condition = partie_droite.partition(" if ")
        premier, _, dernier = calcul.split()

        est_addition = premier == "acc"
        constante = int(dernier if est_addition else premier)

        if condition:
            _, comparaison, seuil = condition.split()
            seuil = int(seuil)

        valeurs_precedentes = set()

        for valeur_apres in valeurs_possibles:
            # Cas 1 : on suppose que le calcul a été exécuté.
            if est_addition:
                valeur_avant = valeur_apres - constante
            else:
                valeur_avant = constante - valeur_apres

            if not condition or condition_respectee(
                valeur_avant, comparaison, seuil
            ):
                valeurs_precedentes.add(valeur_avant)

            # Cas 2 : le calcul a été ignoré, donc acc est resté identique.
            if condition and not condition_respectee(
                valeur_apres, comparaison, seuil
            ):
                valeurs_precedentes.add(valeur_apres)

        valeurs_possibles = valeurs_precedentes

    return valeurs_possibles


with open("input.txt", "r", encoding="utf-8") as fichier:
    instructions = [ligne.strip() for ligne in fichier if ligne.strip()]

# emplacements = trouver_emplacements(instructions, 2026)
# print("Partie 2 :", len(emplacements))  ## trop long

# Pour comparer avec la liste de l'exemple :
# print(sorted(emplacements))

"""Compte les emplacements du jour 11 en propageant des intervalles."""

from argparse import ArgumentParser
from collections import defaultdict


def lire_programme(lignes):
    programme = []
    for ligne in lignes:
        if not ligne.strip():
            continue
        _, droite = ligne.strip().split("=", 1)
        calcul, _, condition = droite.partition(" if ")
        premier, _, dernier = calcul.split()
        addition = premier == "acc"
        constante = int(dernier if addition else premier)
        comparaison, seuil = "", 0
        if condition:
            _, comparaison, seuil_texte = condition.split()
            seuil = int(seuil_texte)
        programme.append((addition, constante, comparaison, seuil))
    return programme


def ajouter_intervalle(evenements, debut, fin, nombre):
    # Chaque entier de [debut, fin] reçoit exactement nombre antécédents.
    if debut <= fin:
        evenements[debut] += nombre
        evenements[fin + 1] -= nombre


def regrouper_intervalles(evenements):
    intervalles = []
    nombre = 0
    debut = None

    for borne in sorted(evenements):
        variation = evenements[borne]
        if variation == 0:
            continue
        if nombre:
            intervalles.append((debut, borne - 1, nombre))
        nombre += variation
        debut = borne

    return intervalles


def compter_emplacements(programme, cible=2026):
    # En remontant chaque instruction, |acc| augmente d'au plus |constante|.
    # Cette borne inclut donc tous les emplacements qui peuvent donner cible.
    limite = abs(cible) + sum(abs(constante) for _, constante, _, _ in programme)
    intervalles = [(-limite, limite, 1)]

    for addition, constante, comparaison, seuil in programme:
        evenements = defaultdict(int)

        for debut, fin, nombre in intervalles:
            # La branche ignorée conserve ses valeurs. La branche exécutée
            # est réduite aux entiers qui satisfont le test strict.
            if comparaison == "<":
                ajouter_intervalle(evenements, max(debut, seuil), fin, nombre)
                fin = min(fin, seuil - 1)
            elif comparaison == ">":
                ajouter_intervalle(evenements, debut, min(fin, seuil), nombre)
                debut = max(debut, seuil + 1)

            if debut <= fin:
                if addition:
                    debut, fin = debut + constante, fin + constante
                else:
                    debut, fin = constante - fin, constante - debut
                ajouter_intervalle(evenements, debut, fin, nombre)

        # Lorsque deux images se recouvrent, on additionne leurs effectifs.
        intervalles = regrouper_intervalles(evenements)

    for debut, fin, nombre in intervalles:
        if debut <= cible <= fin:
            return nombre
    return 0


if __name__ == "__main__":
    analyseur = ArgumentParser(description=__doc__)
    analyseur.add_argument("fichier", nargs="?", default="input.txt")
    arguments = analyseur.parse_args()

    with open(arguments.fichier, encoding="utf-8") as fichier:
        programme = lire_programme(fichier)

    print("Partie 2 :", compter_emplacements(programme))
