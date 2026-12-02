
# Responsable : Lilia Sadji
# Tests unitaires de executeur()

import os
import sys
from unittest.mock import Mock

# Trouver la racine du projet
dossier = os.path.dirname(os.path.abspath(__file__))

while not os.path.isdir(os.path.join(dossier, "GCode")):
    parent = os.path.dirname(dossier)
    if parent == dossier:
        raise ImportError("Dossier GCode introuvable")
    dossier = parent

sys.path.insert(0, dossier)

# Simulation du controle des servos
controle = Mock()
sys.modules["Controle_Servos"] = controle

# Simulation de la calibration
calibration = Mock()
calibration.appliquer_corrections.return_value = (92, 47)
sys.modules["Calibration"] = calibration

from GCode.Interpreteur_GCode import executeur

servos = {
    "epaule": Mock(),
    "coude": Mock(),
    "poignet": Mock()
}

table = {
    "epaule": [],
    "coude": []
}

# Test G1 : deplacement avec calibration
assert executeur(
    servos, "G1", {"S": 90, "E": 45}, table
) is False

calibration.appliquer_corrections.assert_called_once_with(
    90, 45, table
)

controle.deplacer.assert_called_once_with(
    servos, 92, 47
)

# Test M3 : abaisser le stylo
assert executeur(servos, "M3", {}, table) is False

controle.abaisser_stylo.assert_called_once_with(
    servos["poignet"]
)

# Test M5 : relever le stylo
assert executeur(servos, "M5", {}, table) is False

controle.relever_stylo.assert_called_once_with(
    servos["poignet"]
)

# Test M18 : desactiver les servos
assert executeur(servos, "M18", {}, table) is True

controle.desactiver.assert_called_once_with(servos)

# Test commande inconnue
assert executeur(servos, "G28", {}, table) is False

print("Test interpreteur : REUSSI")
