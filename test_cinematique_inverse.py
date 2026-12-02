# Responsable : Lisa
# Test unitaire de cinematique_inverse()

import os
import sys
import math

# Ajouter le dossier de cinematique.py au chemin Python
dossier = os.path.dirname(os.path.abspath(__file__))

while not os.path.isfile(os.path.join(dossier, "Cinematique", "cinematique.py")):
    parent = os.path.dirname(dossier)
    if parent == dossier:
        raise ImportError("Fichier cinematique.py introuvable")
    dossier = parent

sys.path.insert(0, os.path.join(dossier, "Cinematique"))

from cinematique import cinematique_inverse, A_x, A_y, L1, L2, OFFSET_A, OFFSET_B


def position_stylo(servoA, servoB):
    """Cinematique directe : recalcule ou se trouve le stylo a partir des angles."""
    alpha = math.radians(servoA + OFFSET_A)
    beta = math.radians(OFFSET_B - servoB)
    B_x = A_x + L1 * math.sin(alpha)              # position du coude
    B_y = A_y - L1 * math.cos(alpha)
    C_x = B_x + L2 * math.sin(alpha - beta)       # position du stylo
    C_y = B_y - L2 * math.cos(alpha - beta)
    return C_x, C_y


# 1. Points inatteignables : la fonction doit retourner None
points_invalides = [
    (1000, 0),      # trop loin (d > L1 + L2)
    (A_x, A_y),     # sur l'epaule (d == 0)
    (300, 400),     # hors de portee
]

for x, y in points_invalides:
    assert cinematique_inverse(x, y) is None, f"({x}, {y}) devrait retourner None"

# 2. Points atteignables : deux angles valides qui amenent le stylo au bon endroit
points_valides = [(0, 0), (50, 50), (100, 100), (150, 50)]

for x, y in points_valides:
    resultat = cinematique_inverse(x, y)
    assert resultat is not None, f"({x}, {y}) devrait etre atteignable"

    servoA, servoB = resultat
    assert isinstance(servoA, float) and isinstance(servoB, float)
    assert 0 <= servoA <= 180, f"servoA hors plage pour ({x}, {y}) : {servoA}"
    assert 0 <= servoB <= 180, f"servoB hors plage pour ({x}, {y}) : {servoB}"

    C_x, C_y = position_stylo(servoA, servoB)
    assert abs(C_x - x) < 0.01 and abs(C_y - y) < 0.01, \
        f"({x}, {y}) : le stylo arrive en ({C_x:.2f}, {C_y:.2f})"

print("Test cinematique : REUSSI")
