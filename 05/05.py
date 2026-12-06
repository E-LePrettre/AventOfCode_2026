with open("input.txt", "r") as f:
    L = f.read().strip().split()

# supprime ensuite les crochets,
L = [elmt[1:-1] for elmt in L]

def preparer_boutons(L):
    boutons = []

    for elmt in L:

        # Concaténation
        if elmt.isdigit():
            boutons.append(("concat", elmt))

        # Multiplication ou division
        elif elmt[0] in ["*", "/"]:
            boutons.append((elmt[0], int(elmt[1:])))

        # Remplacement
        elif "->" in elmt:
            A, B = elmt.split("->")
            boutons.append(("->", A, B))

        # Conversion en octal ou suppression
        else:
            boutons.append((elmt,))

    return boutons

boutons = preparer_boutons(L)
# print(boutons)

# fonction qui reçoit :
# - le nombre actuellement affiché ;
# - le tuple représentant le bouton utilisé.
# Elle renvoie le nouveau nombre affiché.
def appliquer_bouton(nombre, bouton):

    operation = bouton[0]

    if operation == "concat":
        return int(str(nombre) + bouton[1])

    elif operation == "*":
        return nombre * bouton[1]

    elif operation == "/":
        return nombre // bouton[1]

    elif operation == "->":
        return int(str(nombre).replace(bouton[1], bouton[2]))

    elif operation == "oct":
        return int(oct(nombre)[2:])

    elif operation == "bksp":
        return nombre // 10

# print(appliquer_bouton(12, ("concat", "9")))  # 129
# print(appliquer_bouton(12, ("*", 9)))         # 108
# print(appliquer_bouton(13, ("/", 2)))         # 6
# print(appliquer_bouton(121, ("->", "1", "9"))) # 929
# print(appliquer_bouton(123, ("oct",)))        # 173
# print(appliquer_bouton(123, ("bksp",)))       # 12

def parcours_largeur(boutons):

    # Initialisation
    resultats = {0} # toutes les valeurs découvertes depuis le départ
    niveau = {0} # valeurs à explorer actuellement

    # Parcours des différents niveaux pour 3 pressions
    for i in range(3):

        nouveau_niveau = set() # valeurs découvertes lors de la prochaine pression

        # Exploration des valeurs du niveau courant
        for nombre in niveau:

            # Application de tous les boutons
            for bouton in boutons:

                valeur = appliquer_bouton(nombre, bouton)

                # On conserve uniquement les nouvelles valeurs
                if valeur not in resultats:
                    nouveau_niveau.add(valeur)

        # Mémorisation des valeurs découvertes
        resultats.update(nouveau_niveau)

        # Passage au niveau suivant
        niveau = nouveau_niveau

    return resultats

resultats = parcours_largeur(boutons)
print('partie 1 : ', sum(resultats))

def parcours_largeur_2(boutons):

    # Initialisation
    resultats = {0}
    niveau = {0}

    # Tant qu'il reste des valeurs à explorer
    while len(niveau) > 0:

        nouveau_niveau = set()

        # Exploration des valeurs du niveau courant
        for nombre in niveau:

            # Application de tous les boutons
            for bouton in boutons:

                valeur = appliquer_bouton(nombre, bouton)

                # Vérification des deux conditions
                if valeur <= 9999 and valeur not in resultats:
                    nouveau_niveau.add(valeur)

        # Mémorisation des nouvelles valeurs
        resultats.update(nouveau_niveau)

        # Passage au niveau suivant
        niveau = nouveau_niveau

    return resultats

resultats = parcours_largeur_2(boutons)

print("partie 2 : ",sum(resultats))