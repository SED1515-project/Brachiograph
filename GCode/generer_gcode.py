"""
Génère les fichiers G-code du projet (smiley, lignes, rectangle) à partir
de la cinématique inverse de l'équipe (Interactive/cinematique.py).

À exécuter sur l'ordinateur (pas sur la Pico) :  python GCode/generer_gcode.py
Les fichiers .gcode sont écrits dans le dossier GCode/, à téléverser sur la Pico.

Repère (le même que cinematique.py, en mm) :
  x : distance depuis le bord de la feuille du côté de l'épaule (0 à 216)
  y : position le long du grand côté de la feuille (0 à 279)
Les fichiers contiennent les angles théoriques ; la calibration est
appliquée par executeur() au moment du dessin.
Si les constantes de cinematique.py changent, relancer ce script.
"""
import math
import os
import sys
DOSSIER = os.path.dirname(os.path.abspath(__file__))                 # GCode/
RACINE_PROJET = os.path.dirname(DOSSIER)
sys.path.insert(0, RACINE_PROJET)
from Interactive.Cinematique import cinematique_inverse

LARGEUR = 216        # feuille Lettre, côté perpendiculaire à l'épaule (mm)
LONGUEUR = 279       # côté parallèle à l'épaule (mm)
MARGE = 10           # distance minimale entre le trait et le bord (mm)
PAS = 2              # distance entre deux points d'un trait (mm)


def points_segment(a, b):
    """Découpe le segment a -> b en points espacés d'environ PAS mm."""
    n = max(1, int(math.dist(a, b) / PAS))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def points_arc(cx, cy, r, debut, fin):
    """Points d'un arc de cercle (angles en degrés ; 0° = vers le haut, x croissant)."""
    n = max(2, int(abs(math.radians(fin - debut)) * r / PAS))
    pts = []
    for i in range(n + 1):
        t = math.radians(debut + (fin - debut) * i / n)
        pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return pts


def ecrire(nom_fichier, traits):
    """Écrit un fichier G-code : chaque trait = stylo levé, déplacement au
    premier point, stylo baissé, puis tous les points du trait."""
    lignes = ["M5"]
    for trait in traits:
        for i, (x, y) in enumerate(trait):
            assert MARGE - 0.01 <= x <= LARGEUR - MARGE + 0.01 and MARGE - 0.01 <= y <= LONGUEUR - MARGE + 0.01, \
                "point hors de la feuille : ({:.1f}, {:.1f})".format(x, y)
            angles = cinematique_inverse(x, y)
            if angles is None:
                raise ValueError("point inatteignable : ({:.1f}, {:.1f})".format(x, y))
            lignes.append("G1 S{:.2f} E{:.2f}".format(*angles))
            if i == 0:
                lignes.append("M3")
        lignes.append("M5")
    with open(os.path.join(DOSSIER, nom_fichier), "w") as f:
        f.write("\n".join(lignes) + "\n")
    print("GCode/" + nom_fichier, ":", len(lignes), "lignes")


# Smiley : visage, deux yeux, bouche (centré dans la zone atteignable)
CX, CY = 119, LONGUEUR / 2
ecrire("smiley.gcode", [
    points_arc(CX, CY, 70, 0, 360),               # visage
    points_arc(CX + 25, CY - 25, 7, 0, 360),      # oeil
    points_arc(CX + 25, CY + 25, 7, 0, 360),      # oeil
    points_arc(CX, CY, 42, 130, 230),             # bouche (vers le bas)
])

# Une ligne verticale et une ligne horizontale, qui se croisent au centre
ecrire("lignes.gcode", [
    points_segment((50, CY), (190, CY)),          # verticale (s'éloigne de l'épaule)
    points_segment((CX, 40), (CX, LONGUEUR - 40)),  # horizontale (parallèle à l'épaule)
])

# Rectangle le plus grand possible dans la feuille, avec MARGE mm de marge.
# Du côté de l'épaule, il ne peut pas descendre sous X_PROCHE : plus près,
# le coude devrait se replier au-delà de 0°.
X_PROCHE = 32
coins = [(X_PROCHE, MARGE), (LARGEUR - MARGE, MARGE), (LARGEUR - MARGE, LONGUEUR - MARGE),
         (X_PROCHE, LONGUEUR - MARGE), (X_PROCHE, MARGE)]
rectangle = []
for a, b in zip(coins, coins[1:]):
    rectangle += points_segment(a, b)[(1 if rectangle else 0):]
ecrire("rectangle.gcode", [rectangle])
