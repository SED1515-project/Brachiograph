
# Responsable : Lilia Sadji
# Test unitaire de lire_fichier()

import os
import sys

# Ajouter la racine du projet au chemin Python
dossier = os.path.dirname(os.path.abspath(__file__))

while not os.path.isdir(os.path.join(dossier, "GCode")):
    parent = os.path.dirname(dossier)
    if parent == dossier:
        raise ImportError("Dossier GCode introuvable")
    dossier = parent

sys.path.insert(0, dossier)

from GCode.Analyseur_gcode import lire_fichier

nom_fichier = os.path.join(dossier, "test_gcode_temp.txt")

with open(nom_fichier, "w") as fichier:
    fichier.write(
        "M5\n"
        "\n"
        "G1 S90 E45\n"
        "M3\n"
        "G1 S100 E60\n"
        "M5\n"
        "M18\n"
    )

attendu = [
    ("M5", {}),
    ("G1", {"S": 90.0, "E": 45.0}),
    ("M3", {}),
    ("G1", {"S": 100.0, "E": 60.0}),
    ("M5", {}),
    ("M18", {})
]

try:
    resultat = lire_fichier(nom_fichier)

    assert resultat == attendu

    for commande, parametres in resultat:
        for valeur in parametres.values():
            assert isinstance(valeur, float)

    print("Test analyseur : REUSSI")

finally:
    os.remove(nom_fichier)
