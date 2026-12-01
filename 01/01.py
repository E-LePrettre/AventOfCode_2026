with open("input.txt", "r") as f:
    L = list(map(int, f))


# Construction du dictionnaire d'occurrences
dico = {}

for elmt in L:
    if elmt not in dico:
        dico[elmt] = 1
    else:
        dico[elmt] += 1


# Partie 1 : les trois identifiants les plus fréquents
def produit_des_3_max(dico):
    dico = dico.copy()
    L = []

    for i in range(3):
        maximum = max(dico.values())

        for cle, valeur in dico.items():
            if valeur == maximum:
                L.append(cle)
                break

        del dico[L[-1]]

    produit = 1

    for elmt in L:
        produit *= elmt

    return produit


# Partie 2 : les trois identifiants les moins fréquents
def produit_des_3_min(dico):
    dico = dico.copy()
    L = []

    for i in range(3):
        minimum = min(dico.values())

        for cle, valeur in dico.items():
            if valeur == minimum:
                L.append(cle)
                break

        del dico[L[-1]]

    produit = 1

    for elmt in L:
        produit *= elmt

    return produit


print(produit_des_3_max(dico))  # 60660620
print(produit_des_3_min(dico))  # 506810304