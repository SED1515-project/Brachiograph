from time import sleep
from Controle_servos import positionner

ANGLE_REFERENCE = 90    # position de l'autre servo pendant la calibration


def calibrer(nom, servo, autre, fichier, debut=0, pas=10):
    """
    Responsable: labessi

    Effectue une séquence de calibration pour un servo à la fois. L'autre
    servo est maintenu à une position de référence. Pour chaque angle
    demandé, l'équipe mesure l'angle physique et ajoute la mesure au
    fichier de calibration.

    Entrées : nom (str, 'epaule' ou 'coude'); servo (objet PWM à calibrer);
              autre (objet PWM maintenu à 90 degrés); fichier (str, chemin
              du fichier); debut (int, angle initial); pas (int, intervalle,
              normalement 10 degrés).
    Sorties : aucune (None); les mesures sont ajoutées au fichier.
    Appels : positionner(), sleep(), input(), écriture de fichier.
    """
    positionner(autre, ANGLE_REFERENCE)

    for desire in range(debut, 181, pas):
        positionner(servo, desire)
        sleep(1)
        rep = input("{} {} deg -> angle mesure (Entree = sauter, q = arreter) : ".format(nom, desire))

        if rep == "q":
            return
        if rep:
            with open(fichier, "a") as f:      # "a" : ajoute la mesure à la fin du fichier
                f.write("{} {} {}\n".format(nom, desire, float(rep)))


def calibration_configuration(fichier):
    """
    Responsable: TheKingyveL

    Lit les mesures stockées dans le fichier et construit une table de
    corrections distincte pour l'épaule et le coude. Chaque mesure associe
    l'angle demandé à l'erreur (angle demandé - angle mesuré). Trie les
    points pour permettre l'interpolation.

    Entrées : fichier (str, chemin du fichier de calibration).
    Sorties : dict de la forme {'epaule': [(angle, correction), ...],
              'coude': [(angle, correction), ...]}.
    Appels : ouverture/lecture de fichier, conversion numérique, tri.
    """
    table = { "epaule": [], "coude": [] }
    try:
        with open(fichier, "r") as f:
            for ligne in f:
                # On ignore les lignes de commentaires ou vides
                if ligne.startswith("#") or not ligne.strip():
                    continue
                # Pour les lignes du type "epaule 50 50.5"
                morceaux = ligne.strip().split()
                if len(morceaux) == 3:
                    servo = morceaux[0]
                    demande = float(morceaux[1])
                    mesure = float(morceaux[2])
                    erreur = demande - mesure # On calcule l'erreur
                    
                     if servo == 'epaule':
                        table['epaule'].append((demande, erreur))
                    elif servo == 'coude':
                        table['coude'].append((demande, erreur))
                    # On trie les listes par angle demandé croissant
        table['epaule'].sort(key=lambda x: x[0])
        table['coude'].sort(key=lambda x: x[0])
        
    except OSError:
        print(f"Fichier {fichier} introuvable.")
        
    return table 


def correction(points, angle):
    """
    Responsable: TheKingyveL

    Calcule une correction pour l'angle demandé par interpolation linéaire
    entre deux mesures voisines. Si aucune paire ne couvre l'angle, la
    correction prévue est 0.0, conformément au principe du Lab 8.

    Entrées : points (liste de tuples (angle_mesure, correction));
              angle (float, angle désiré en degrés).
    Sorties : float, correction en degrés.
    Appels : parcours des points et calcul d'interpolation.
    """
    if not points:
        return 0.0
        
    # Si l'angle est plus petit que le premier point mesuré
    if angle <= points[0][0]:
        return points[0][1]
        
    # Si l'angle est plus grand que le dernier point mesuré
    if angle >= points[-1][0]:
        return points[-1][1]
        
    # Interpolation linéaire entre deux points
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i+1]
        
        if x1 <= angle <= x2:
            # Règle de trois pour trouver la correction
            pente = (y2 - y1) / (x2 - x1)
            return y1 + pente * (angle - x1)
            
        return 0.0


def appliquer_corrections(epaule, coude, table_calibration):
    """
    Responsable: TheKingyveL

    Applique séparément la correction de l'épaule et du coude aux angles
    calculés. Un angle égal à None reste None, afin de permettre les
    déplacements partiels déjà acceptés par deplacer().

    Entrées : epaule et coude (float ou None, degrés); table_calibration
              (dict produit par calibration_configuration()).
    Sorties : tuple (epaule_corrigee, coude_corrige), valeurs en degrés.
    Appels : correction() pour chaque angle présent.
    """
    # Initialisation
    epaule_corrigee = None
    coude_corrigee = None
    # Calcul de correction des angles
    if epaule is not None:
        corr_ep = correction(table_calibration.get('epaule', []), epaule)
        epaule_corrigee = epaule + corr_ep
    if coude is not None:
        corr_co = correction(table_calibration.get('coude', []), coude)
        coude_corrigee = coude + corr_co
    
    return epaule_corrigee, coude_corrigee
