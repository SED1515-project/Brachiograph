
# Responsable : Lilia Sadji
# Test unitaire de lire_fichier()

from Analyseur_gcode import lire_fichier
import os

with open("test_gcode.txt", "w") as fichier:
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

resultat = lire_fichier("test_gcode.txt")

assert resultat == attendu

for commande, parametres in resultat:
    for valeur in parametres.values():
        assert isinstance(valeur, float)

os.remove("test_gcode.txt")

print("Test analyseur : REUSSI")
