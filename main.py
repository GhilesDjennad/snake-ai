"""
Point d'entrée de SnA*KLR.

Ce fichier est le point de départ du programme.
Il initialise les modules nécessaires (pygame et audio),
puis lance le gestionnaire d'écrans du jeu.
"""

import pygame

# Import du gestionnaire d'écrans.
# Cette classe est responsable de gérer les différentes interfaces du jeu (menu, jeu, etc.).
from ui.screen_manager import ScreenManager

# Import du gestionnaire de sons.
# Il permet d'initialiser et charger les effets sonores du jeu.
from ui.sound_manager import init_sounds

def main():

    # Initialise les modules pygame nécessaires
    pygame.init()

    # Initialise le système audio et charge les effets sonores.
    init_sounds()

    # Création d'un objet Clock pygame pour contrôler la vitesse d'exécution du jeu (nombre d'images par seconde).
    clock = pygame.time.Clock()

    # Création du gestionnaire d'écrans.
    # Il reçoit l'horloge pour pouvoir contrôler le framerate dans la boucle principale.
    manager = ScreenManager(clock)

    # Lance la boucle principale du jeu.
    manager.run()

if __name__ == "__main__":
    main()