
# Responsable : Lilia Sadji
# Tests unitaires de executeur()

import sys
from unittest.mock import Mock

# Simulation du controle des servos
controle = Mock()
sys.modules["Controle_servos"] = controle

from Interpreteur_gcode import executeur

servos = {
    "epaule": Mock(),
    "coude": Mock(),
    "poignet": Mock()
}

# Test G1
assert executeur(
    servos, "G1", {"S": 90, "E": 45}
) is False

controle.deplacer.assert_called_with(
    servos, 90, 45
)

# Test M3
assert executeur(servos, "M3", {}) is False

controle.abaisser_stylo.assert_called_with(
    servos["poignet"]
)

# Test M5
assert executeur(servos, "M5", {}) is False

controle.relever_stylo.assert_called_with(
    servos["poignet"]
)

# Test M18
assert executeur(servos, "M18", {}) is True

controle.desactiver.assert_called_with(servos)

print("Test interpreteur : REUSSI")
