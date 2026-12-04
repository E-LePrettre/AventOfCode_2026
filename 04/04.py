with open("input.txt", "r") as f:
    L = list(map(str.strip, f))


# l'idée est de trouver la taille minimale d'un motif répétitif compatible avec les couleurs imposées par le code-barre

def longueur_minimale(code_barre):
    """Renvoie la longueur minimale du motif compatible."""
    k = 1
    compatible = False

    while not compatible:
        dico = {}
        compatible = True

        for i in range(len(code_barre)):
            if code_barre[i] != '?':

                # Les clés = positions dans le motif (i % k)
                # Les valeurs = couleurs imposées à ces positions

                # Si la clé n'existe pas
                if i % k not in dico:
                    dico[i % k] = code_barre[i]

                # Si la clé existe avec une couleur différente
                elif code_barre[i] != dico[i % k]:
                    # Il faut tout recommencer car le motif est incompatible
                    compatible = False
                    k += 1
                    break

    return k


def total_instructions(L):
    """Renvoie le nombre total d'instructions nécessaires."""
    total = 0

    for code_barre in L:
        total += longueur_minimale(code_barre)

    return total


# Partie 1
print("Partie 1 : ",total_instructions(L))

# Il suffit de concaténer toutes les chaînes de caractères de ta liste L à l'aide de la méthode join().
code_barre = "".join(L)
print("Partie 2 : ",longueur_minimale(code_barre))



