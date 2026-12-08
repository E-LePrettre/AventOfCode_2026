with open("input.txt", "r") as f:
    L = f.read().splitlines()

dico = {}

for ligne in L:
    nom, instruction = ligne.split(" is ")
    dico[nom] = instruction

for cle, instruction in dico.items():

    # Position absolue
    if instruction.startswith("at "):
        coordonnees = instruction.split()[1]
        x, y = map(int, coordonnees.split(","))
        dico[cle] = (x, y)

    # Position relative
    elif " from " in instruction:
        deplacement, reference = instruction.split(" from ")
        dx, dy = map(int, deplacement.split(","))
        dico[cle] = (dx, dy, reference)

    # Milieu de deux positions
    elif instruction.startswith("between "):
        mots = instruction.split()
        point1 = mots[1]
        point2 = mots[3]
        dico[cle] = (point1, point2)

print(dico)

def trouver_position(dico, nom):
    instruction = dico[nom]

    # Cas 1 : position absolue ou déjà calculée
    if len(instruction) == 2 and isinstance(instruction[0], (int, float)):
        return instruction

    # Cas 2 : position relative
    elif len(instruction) == 3:
        dx, dy, reference = instruction

        # Recherche récursive de la position de référence
        x_ref, y_ref = trouver_position(dico, reference)

        # Calcul et mémorisation des coordonnées
        dico[nom] = (x_ref + dx, y_ref + dy)

    # Cas 3 : milieu de deux positions
    elif len(instruction) == 2 and isinstance(instruction[0], str):
        point1, point2 = instruction

        # Recherche récursive des deux positions
        x1, y1 = trouver_position(dico, point1)
        x2, y2 = trouver_position(dico, point2)

        # Calcul et mémorisation du milieu
        dico[nom] = ((x1 + x2) / 2, (y1 + y2) / 2)

    return dico[nom]


x, y = trouver_position(dico, "SHOVEL")
print(f"Partie 1 : {int(x)},{int(y)}")



# Il y a plusieurs instructions pour une même position

dico2 = {}

for ligne in L:
    nom, instruction = ligne.split(" is ")

    if nom not in dico2:
        dico2[nom] = []

    dico2[nom].append(instruction)

print("Nombre d'instructions :", len(L))

print("Nombre de positions définies :", len(dico2))

cpt = 0

for nom, instructions in dico2.items():
    if len(instructions) > 1:
        cpt += 1

print("Nombre de positions avec plusieurs définitions :", cpt)

# Nombre d'instructions : 804
# Nombre de positions définies : 609
# Nombre de positions avec plusieurs définitions : 183
# résolution par système d'équations linéaires,

#################### PARTIE 2 ####################

from sympy import symbols, linsolve

variables = {}


def creer_variables(nom):
    # Création des deux inconnues associées à une position
    if nom not in variables:
        variables[nom] = symbols(f"x_{nom} y_{nom}")

    return variables[nom]


# Construction des deux systèmes d'équations
equations_x = []
equations_y = []

for ligne in L:

    nom, instruction = ligne.split(" is ")

    x, y = creer_variables(nom)

    # Cas 1 : position absolue
    if instruction.startswith("at "):

        coordonnees = instruction.split()[1]
        a, b = map(int, coordonnees.split(","))

        equations_x.append(x - a)
        equations_y.append(y - b)

    # Cas 2 : position relative
    elif " from " in instruction:

        deplacement, reference = instruction.split(" from ")
        dx, dy = map(int, deplacement.split(","))

        x_ref, y_ref = creer_variables(reference)

        equations_x.append(x - x_ref - dx)
        equations_y.append(y - y_ref - dy)

    # Cas 3 : milieu de deux positions
    elif instruction.startswith("between "):

        mots = instruction.split()
        point1 = mots[1]
        point2 = mots[3]

        x1, y1 = creer_variables(point1)
        x2, y2 = creer_variables(point2)

        equations_x.append(2 * x - x1 - x2)
        equations_y.append(2 * y - y1 - y2)


# Liste des inconnues de chaque système
inconnues_x = []
inconnues_y = []

for nom in variables:

    x, y = variables[nom]

    inconnues_x.append(x)
    inconnues_y.append(y)


# Résolution des deux systèmes d'équations
solutions_x = linsolve(equations_x, inconnues_x)
solutions_y = linsolve(equations_y, inconnues_y)

if not solutions_x or not solutions_y:
    raise ValueError("Système sans solution")


# Récupération des solutions
resultats_x = next(iter(solutions_x))
resultats_y = next(iter(solutions_y))


# Recherche de l'indice de la position X
indice = list(variables.keys()).index("X")


# Récupération des coordonnées de X
x = resultats_x[indice]
y = resultats_y[indice]


# Vérification que X ne dépend plus d'autres inconnues
if x.free_symbols or y.free_symbols:
    print("Position X indéterminée :", x, y)
else:
    print(f"Partie 2 : {x},{y}")

