#reponsable: ScNova
#ce fichier test a ete ecrit a l'aide de AI
import os
import sys

import unittest
from types import ModuleType
from unittest.mock import Mock, patch

#finding the path of the file
project_path = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)
sys.path.insert(0, project_path)


#fake machine module
machine_mock = ModuleType("machine")

#adding the fake machine attributes
setattr(machine_mock,"Pin", Mock())
setattr(machine_mock,"PWM", Mock())
setattr(machine_mock,"ADC", Mock())

machine_mock.Pin.IN = 1
machine_mock.Pin.PULL_DOWN = 2

with patch.dict (sys.modules, {"machine": machine_mock}):
    import Controle_Servos as commande



class Test_Controle_Servos(unittest.TestCase):

    def setUp(self):

        # Create fake servos, just like in the main program
        self.servos = {
            "epaule": Mock(),
            "coude": Mock(),
            "poignet": Mock()
        }

    def test_creer_servo(self):
        #ARRANGE
        pin = 5
        servo_mock = Mock()

        #ACT
        with patch.object(commande, "Pin") as mock_pin:
            with patch.object(commande, "PWM", return_value=servo_mock) as mock_pwm:

                resultat = commande.creer_servo(pin)

        #ASSERT
        mock_pin.assert_called_once_with(pin)

        mock_pwm.assert_called_once_with(mock_pin.return_value)

        servo_mock.freq.assert_called_once_with(50)

        self.assertIs(resultat, servo_mock)


    def test_positionner(self):

        #ARRANGE
        servo= self.servos["epaule"]
        angle = 180

        #ACT
        with patch.object(commande,"traduit", return_value=32768) as mock_traduit:

            resultat = commande.positionner(servo,angle)

        #ASSERT
        mock_traduit.assert_called_once_with(angle)

        servo.duty_u16.assert_called_once_with(32768)

        self.assertIsNone(resultat)



    def test_deplacer_epaule_seulement(self):

        #ACT
        with patch.object(commande, "positionner") as mock_positionner:
            with patch.object(commande, "sleep") as mock_sleep:

                commande.deplacer(self.servos, S_valeur=45)

        #ASSERT
        mock_positionner.assert_called_once_with(self.servos["epaule"], 45 + commande.OFFSET_EPAULE)

        mock_sleep.assert_called_once_with(commande.PAUSE_DEPLACEMENT_S)


    def test_deplacer_coude_seulement(self):

        #ACT
        with patch.object(commande, "positionner") as mock_positionner:
            with patch.object(commande, "sleep") as mock_sleep:

                commande.deplacer(self.servos, E_valeur=90)

        #ASSERT
        mock_positionner.assert_called_once_with(self.servos["coude"],90 + commande.OFFSET_COUDE)

        mock_sleep.assert_called_once_with(commande.PAUSE_DEPLACEMENT_S)


    def test_deplacer_aucun_servo(self):

        #ACT
        with patch.object(commande, "positionner") as mock_positionner:
            with patch.object(commande, "sleep") as mock_sleep:

                commande.deplacer(self.servos)

        #ASSERT
        mock_positionner.assert_not_called()

        mock_sleep.assert_called_once_with(commande.PAUSE_DEPLACEMENT_S)
    def test_desactiver(self):

        # ARRANGE
        servos = self.servos

        # ACT
        resultat = commande.desactiver(servos)

        # ASSERT
        servos["epaule"].deinit.assert_called_once()
        servos["coude"].deinit.assert_called_once()
        servos["poignet"].deinit.assert_called_once()

        self.assertIsNone(resultat)

    def test_relever_stylo(self):

        #ARRANGE
        servo = self.servos["poignet"]

        #ACT
        with patch.object(commande, "traduit", return_value=12345) as mock_traduit:
            with patch.object(commande, "sleep") as mock_sleep:

                commande.relever_stylo(servo)

        #ASSERT
        mock_traduit.assert_called_once_with(commande.ANGLE_STYLO_HAUT)

        servo.duty_u16.assert_called_once_with(12345)

        mock_sleep.assert_called_once_with(commande.PAUSE_STYLO_S)


    def test_abaisser_stylo(self):

        #ARRANGE
        servo = self.servos["poignet"]

        #ACT
        with patch.object(commande, "traduit", return_value=12345) as mock_traduit:
            with patch.object(commande, "sleep") as mock_sleep:

                commande.abaisser_stylo(servo)

        #ASSERT
        mock_traduit.assert_called_once_with(commande.ANGLE_STYLO_BAS)

        servo.duty_u16.assert_called_once_with(12345)

        mock_sleep.assert_called_once_with(commande.PAUSE_STYLO_S)


if __name__ == "__main__":
    unittest.main(verbosity=2)
