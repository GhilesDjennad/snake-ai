"""
main.py
-------
Point d'entrée de SnA*KLR.
"""

import pygame
from ui.screen_manager import ScreenManager

# audio support
from ui.sound_manager import init_sounds

def main():
    pygame.init()
    # initialise le mixer et charge les effets sonores (chargement unique)
    init_sounds()

    clock = pygame.time.Clock()
    manager = ScreenManager(clock)
    manager.run()

if __name__ == "__main__":
    main()