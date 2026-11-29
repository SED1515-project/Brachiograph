from GCode.Analyseur_gcode import lire_fichier
from GCode.Interpreteur_gcode import executeur
from Interactive.Lecteur_potentiometre import lecture
from Interactive.cinematique import cinematique_inverse
from Controle_servos import creer_servo, desactiver, retour_position_initial, deplacer, abaisser_stylo, relever_stylo
from Calibration import calibrer, calibration_configuration, appliquer_corrections


# Configuration des broches
PIN_EPAULE = 0
PIN_COUDE = 1
PIN_POIGNET = 2

#position initiale
x_init = 108
y_init = 139.5

FICHIER_CALIBRATION = "Interactive/calibration_données_modifié.txt"

FICHIERS_GCODE = {
    1: "line.gcode",
    2: "circle.gcode",
    3: "square.gcode",
    4: "circle_and_square.gcode"
}

# used AI to make this function
def interactive(servos, table_calibration):
    """Responsable: labessi

    Initialise la position, lit continuellement les potentiomètres et le
    bouton, convertit les coordonnées en angles, applique les corrections
    de calibration puis commande les servos et le stylo.
    Ctrl+C relève le stylo et ramène au menu.

    Entrées : servos (dict des servos); table_calibration (dict).
    Sorties : aucune (boucle interactive).
    Appels : retour_position_initial(), lecture(), cinematique_inverse(),
             appliquer_corrections(), deplacer(), abaisser_stylo(),
             relever_stylo()."""

    # Return to initial position
    angles = cinematique_inverse(x_init, y_init)
    if angles is None:
        print("Position initiale inatteignable : verifier x_init et y_init")
        return
    epaule, coude = appliquer_corrections(angles[0], angles[1], table_calibration)
    retour_position_initial(servos, epaule, coude)

    dernier_state = False
    dernier_x = x_init
    dernier_y = y_init

    print("Mode interactif (Ctrl+C pour revenir au menu)")
    try:
        while True:

            # Read potentiometers and button
            dx, dy, state = lecture()

            # Calculate actual pen position
            x = x_init + dx
            y = y_init + dy

            # Calculate servo angles when position changes
            if x != dernier_x or y != dernier_y:

                angles = cinematique_inverse(x, y)

                if angles is not None:
                    epaule, coude = appliquer_corrections(angles[0], angles[1], table_calibration)
                    deplacer(servos, epaule, coude)

                dernier_x = x
                dernier_y = y

            # Control the pen
            if state != dernier_state:

                if state:
                    abaisser_stylo(servos["poignet"])
                else:
                    relever_stylo(servos["poignet"])

                dernier_state = state

    except KeyboardInterrupt:
        relever_stylo(servos["poignet"])

            

def gcode(servos, nom_fichier, table_calibration):
    """
    Responsable: labessi

    Lit le fichier G-code, puis transmet chaque commande et ses paramètres
    à l'interpréteur jusqu'à la fin du fichier ou jusqu'à une commande M18.

    Entrées : servos (dict); nom_fichier (str); table_calibration (dict).
    Sorties : booléen - True si l'exécution a été arrêtée par M18,
              False si toutes les commandes ont été traitées.
    Appels : lire_fichier(), executeur().
    """

    # Lit le fichier G-Code et récupère la liste des instructions
    try:
        instructions = lire_fichier(nom_fichier)
    except OSError:
        print("Fichier introuvable :", nom_fichier)
        return False

    # Exécute les instructions dans l'ordre du fichier
    for commande, parametres in instructions:
        if executeur(servos, commande, parametres, table_calibration):
            return True

    return False
    

def main():
    """
    Responsable: labessi

    Crée les trois servos, charge la table de calibration, affiche le menu,
    lance le mode choisi et permet de démarrer la calibration. Si un G-code
    retourne le signal d'arrêt M18, termine le programme sans désactiver
    deux fois les servos.

    Entrées : aucune (configuration locale du programme).
    Sorties : aucune (None).
    Appels : creer_servo(), calibrer(), calibration_configuration(), interactive(),
             gcode(), desactiver().
    """

    servos = {
            "epaule": creer_servo(PIN_EPAULE),
            "coude": creer_servo(PIN_COUDE),
            "poignet": creer_servo(PIN_POIGNET)
            }
    
    table_calibration = calibration_configuration(FICHIER_CALIBRATION)
    
    while True:
    
        choix = input("\nChoisissez un mode:\n" 
                      "1. Interactif\n"
                      "2. Fichier G-Code\n"
                      "3. Calibration\n"
                      "0. Quitter\n"
                      "Votre choix: ")
    
        if choix == "1":

            interactive(servos, table_calibration)

        elif choix == "2":

            while True:

                print("---FICHIERS DISPONIBLES---")
                for num, fichier in FICHIERS_GCODE.items():
                    print(num, ".", fichier)
                print("0. Retour au menu principal")

                try:
                    choix_dessin = int(input("choisissez un dessin: "))

                    if choix_dessin in FICHIERS_GCODE:
                        if gcode(servos, FICHIERS_GCODE[choix_dessin], table_calibration):
                            # M18 : les servos sont déjà désactivés
                            print("Fin du programme (M18)")
                            return

                    elif choix_dessin == 0:
                        break

                    else:
                        print("Choix invalide")

                except ValueError:
                    print("Erreur: Veuillez entrer un nombre valide")

        elif choix == "3":

            if input("Effacer les anciennes mesures et recalibrer ? (o/n) ") == "o":
                with open(FICHIER_CALIBRATION, "w") as f:
                    f.write("# servo angle_desire angle_mesure\n")
                calibrer("epaule", servos["epaule"], servos["coude"], FICHIER_CALIBRATION, 50)
                calibrer("coude", servos["coude"], servos["epaule"], FICHIER_CALIBRATION)
                table_calibration = calibration_configuration(FICHIER_CALIBRATION)

        elif choix == "0":
            print("Fin du programme")
            desactiver(servos)
            break

        else:
            print("Mode non reconnu")


if __name__ == "__main__":
    main()
