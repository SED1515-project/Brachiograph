#reponsable: ScNova
#ce fichier test a ete ecrit a l'aide de AI
import sys
import os

# Get the Brachiograph root directory
project_path = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../..")
)

# Add Brachiograph to Python's search path
sys.path.insert(0, project_path)

from types import ModuleType
from unittest.mock import Mock, patch
import unittest

# creer des faux adc
adc_x = Mock()
adc_y = Mock()
stylo_pin = Mock()
# un faux module machine et ses attribut ADC et Pin
machine_mock = ModuleType("machine")
setattr(machine_mock, "ADC", Mock(side_effect= [adc_x,adc_y]))
setattr(machine_mock, "Pin", Mock(side_effect = [Mock(), Mock(), stylo_pin]))

machine_mock.Pin.IN = 1
machine_mock.Pin.PULL_DOWN = 2



with patch.dict(sys.modules,{"machine": machine_mock}):
    from Interactive import Lecteur_Potentiometre as lecteur


class Test_Lecteur_Potentiometre(unittest.TestCase):
    def setUp(self):
        # Reset global variables
        lecteur.x = 0.0
        lecteur.y = 0.0
        lecteur.ancien_x = None
        lecteur.ancien_y = None

        # Reset X potentiometer mock
        lecteur.potentiometre_X.read_u16.reset_mock()
        lecteur.potentiometre_X.read_u16.side_effect = None
        lecteur.potentiometre_X.read_u16.return_value = 0

        # Reset Y potentiometer mock
        lecteur.potentiometre_Y.read_u16.reset_mock()
        lecteur.potentiometre_Y.read_u16.side_effect = None
        lecteur.potentiometre_Y.read_u16.return_value = 0

        # Reset button mock
        lecteur.stylo.value.reset_mock()
        lecteur.stylo.value.side_effect = None
        lecteur.stylo.value.return_value = 0

    def test_lecture(self):

        # ARRANGE: Simulate potentiometer readings
        lecteur.potentiometre_X.read_u16.side_effect = [1000, 2000]
        lecteur.potentiometre_Y.read_u16.side_effect = [1000, 3000]

        lecteur.stylo.value.return_value = 1

        # ACT: Call lecture() twice
        lecteur.lecture()  # First reading: initialize previous values
        resultat = lecteur.lecture()  # Second reading: calculate movement

        # ASSERT: Verify the results
        expected_x = 1000 * lecteur.DISTANCE / lecteur.ADC_MAX
        expected_y = 2000 * lecteur.DISTANCE / lecteur.ADC_MAX

        self.assertAlmostEqual(resultat[0], expected_x)
        self.assertAlmostEqual(resultat[1], expected_y)
        self.assertEqual(resultat[2], 1)



    def test_reinitialiser_lecture(self):

        # ARRANGE
        lecteur.x = 50.0
        lecteur.y = 30.0

        lecteur.potentiometre_X.read_u16.return_value = 1500
        lecteur.potentiometre_Y.read_u16.return_value = 2500

        # ACT
        lecteur.reinitialiser_lectures()

        # ASSERT
        self.assertEqual(lecteur.x, 0)
        self.assertEqual(lecteur.y, 0)

        self.assertEqual(lecteur.ancien_x, 1500)
        self.assertEqual(lecteur.ancien_y, 2500)

if __name__=="__main__":
    unittest.main(verbosity=2)
