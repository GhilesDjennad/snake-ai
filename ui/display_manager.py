"""
Gère la fenêtre pygame et le mode plein écran.
"""

import pygame

try:
    from game.settings import UI_LOGICAL_W as LOGICAL_W, UI_LOGICAL_H as LOGICAL_H
    from game.settings import UI_DEFAULT_W as DEFAULT_W, UI_DEFAULT_H as DEFAULT_H
except ImportError:
    LOGICAL_W = 960
    LOGICAL_H = 720
    DEFAULT_W = 1100
    DEFAULT_H = 760


class DisplayManager:
    """
    Cette classe gère l'affichage principal du jeu.

    Elle s'occupe de :
    - créer la fenêtre pygame
    - gérer le mode plein écran
    - effectuer le rendu final en adaptant la surface logique à la taille réelle de la fenêtre
    """

    def __init__(self):
        # Indique si le jeu est actuellement en plein écran
        self.is_fullscreen = False

        # Surface logique du jeu.
        # Toute l'interface du jeu est dessinée sur cette surface fixe.
        # Elle sera ensuite mise à l'échelle vers la vraie fenêtre.
        self._logical = pygame.Surface((LOGICAL_W, LOGICAL_H))

        # Création de la fenêtre principale redimensionnable.
        # La taille utilisée est la taille par défaut définie plus haut.
        self._window  = pygame.display.set_mode(
            (DEFAULT_W, DEFAULT_H), pygame.RESIZABLE
        )

        # Définition du titre de la fenêtre.
        pygame.display.set_caption("SnA*KLR")

    def get_surface(self) -> pygame.Surface:
        """
        Retourne la surface logique.
        """
        return self._logical

    def toggle_fullscreen(self):
        """
        Active ou désactive le mode plein écran.
        """

        # Inverse l'état du plein écran
        self.is_fullscreen = not self.is_fullscreen

        # Réinitialise le système d'affichage pygame
        pygame.display.quit()
        pygame.display.init()

        # Si le mode plein écran est activé
        if self.is_fullscreen:
            self._window = pygame.display.set_mode(
                (0, 0), pygame.FULLSCREEN | pygame.HWSURFACE | pygame.DOUBLEBUF
            )

        # Sinon on revient au mode fenêtre classique
        else:
            self._window = pygame.display.set_mode(
                (DEFAULT_W, DEFAULT_H), pygame.RESIZABLE
            )

        # Réapplique le titre de la fenêtre
        pygame.display.set_caption("SnA*KLR")

    def present(self):
        """
        Mise à l'échelle de la surface logique vers la fenêtre physique.

        La surface logique (taille fixe) est redimensionnée pour
        correspondre à la taille actuelle de la fenêtre.
        """

        # Récupère la taille actuelle de la fenêtre
        ww, wh = self._window.get_size()

        # Mise à l'échelle de la surface logique
        scaled = pygame.transform.smoothscale(self._logical, (ww, wh))

        # Copie de l'image redimensionnée dans la fenêtre
        self._window.blit(scaled, (0, 0))

        # Met à jour l'affichage de la fenêtre
        pygame.display.flip()