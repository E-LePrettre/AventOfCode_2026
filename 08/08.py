with open("input.txt", "r") as f:
    L = f.read().splitlines()


seed = L[0].split(": ")[1]
debut = int(L[1].split(": ")[1])
longueur = int(L[2].split(": ")[1])


def construire_chaine(seed, taille_minimale):
    chaine = seed
    n = 1
    # Tant que la chaîne ne contient pas assez de caractères
    while len(chaine) < taille_minimale:

        # Extraire n caractères à partir de la position n
        extrait = chaine[n - 1 : 2 * n - 1]
        extrait = extrait[::-1]
        chaine += extrait # on ajoute les caractères à la chaîne
        n += 1 # on passe à l'étape suivante

    return chaine


def trouver_mot_de_passe(seed, debut, longueur):

    taille_minimale = debut + longueur - 1 # Calculer la taille minimale nécessaire
    chaine = construire_chaine(seed, taille_minimale) # Construire la chaîne
    return chaine[debut - 1 : debut - 1 + longueur]  # Extraire le mot de passe


print("Partie 1 :", trouver_mot_de_passe(seed, debut, longueur))

#Il est donc impossible, en pratique, de conserver k=la stratégie de construction de la chaîne entière
#on va complètement inverser lr raisonnement.
# Chaque caractère ajouté à la chaîne est la copie d'un caractère déjà présent dans celle-ci.
# pas création de nouveau caractère.
# Pour retrouver un caractère situé à une position quelconque :
# 1. Déterminer à quelle étape ce caractère a été ajouté.
# 2. Calculer sa position dans le bloc ajouté.
# 3. Retrouver la position du caractère original avant l'inversion.
# 4. Recommencer tant que cette position ne correspond pas à un caractère de la graine.


from math import isqrt


def trouver_etape(seed, position):

    # Nombre de caractères ajoutés nécessaires
    q = position - len(seed)

    # Calcul mathématique du numéro de l'étape
    n = (isqrt(1 + 8 * q) - 1) // 2

    # Arrondir à l'entier supérieur si nécessaire
    if n * (n + 1) // 2 < q:
        n += 1

    return n


def trouver_caractere(seed, position):

    # Cas de base : le caractère appartient à la graine
    if position <= len(seed):
        return seed[position - 1]

    # Déterminer l'étape de création du caractère
    n = trouver_etape(seed, position)

    # Calculer la taille de la chaîne avant cette étape
    taille_avant = len(seed) + n * (n - 1) // 2

    # Calculer le décalage dans le bloc ajouté
    decalage = position - taille_avant - 1

    # Retrouver la position originale du caractère
    position_originale = 2 * n - 1 - decalage

    # Appel récursif
    return trouver_caractere(seed, position_originale)


def trouver_mot_de_passe_2(seed, debut, longueur):

    mot_de_passe = ""

    # Rechercher chaque caractère du mot de passe
    for position in range(debut, debut + longueur):

        mot_de_passe += trouver_caractere(seed, position)

    return mot_de_passe


print("Partie 2 :", trouver_mot_de_passe_2(
    seed,
    debut + 100000000000000,
    longueur
))