"""
ui/sound_manager.py
-------------------
Centralise le chargement et la lecture des effets sonores.
Les modules de l'interface peuvent importer les fonctions `play_*`
et ne se préoccupent pas de la gestion du mixer.

Les fichiers sont chargés une fois au démarrage via `init_sounds()`.
"""

import pygame
from typing import Optional

# objets Sound chargés à l'initialisation
click_sound: Optional[pygame.mixer.Sound] = None
eat_sound: Optional[pygame.mixer.Sound] = None
game_over_sound: Optional[pygame.mixer.Sound] = None


def init_sounds():
    """Initialise le mixer et charge les fichiers son.

    Doit être appelé une seule fois après `pygame.init()`.
    Les erreurs de chargement sont capturées pour éviter de planter le jeu.
    """
    # s'assurer que le mixer est prêt
    try:
        pygame.mixer.init()
    except Exception as e:
        print(f"[Audio] mixer init failed: {e}")

    global click_sound, eat_sound, game_over_sound
    try:
        click_sound = pygame.mixer.Sound("assets/sounds/click.mp3")
    except Exception as e:
        print(f"[Audio] could not load click.mp3: {e}")

    try:
        eat_sound = pygame.mixer.Sound("assets/sounds/eat.mp3")
    except Exception as e:
        print(f"[Audio] could not load eat.mp3: {e}")

    try:
        game_over_sound = pygame.mixer.Sound("assets/sounds/game_over.wav")
    except Exception as e:
        print(f"[Audio] could not load game_over.wav: {e}")


# fonctions de lecture utilitaires

def play_click():
    if click_sound:
        click_sound.play()


def play_eat():
    if eat_sound:
        eat_sound.play()


def play_game_over():
    if game_over_sound:
        game_over_sound.play()
