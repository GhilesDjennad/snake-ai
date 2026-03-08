"""
ui/display_manager.py
---------------------
Gère la fenêtre pygame et le mode plein écran.
La surface logique est fixe (LOGICAL_W x LOGICAL_H).
La mise à l'échelle vers la fenêtre physique est faite dans present().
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

    def __init__(self):
        self.is_fullscreen = False
        self._logical = pygame.Surface((LOGICAL_W, LOGICAL_H))
        self._window  = pygame.display.set_mode(
            (DEFAULT_W, DEFAULT_H), pygame.RESIZABLE
        )
        pygame.display.set_caption("SnA*KLR")

    def get_surface(self) -> pygame.Surface:
        return self._logical

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        pygame.display.quit()
        pygame.display.init()
        if self.is_fullscreen:
            self._window = pygame.display.set_mode(
                (0, 0), pygame.FULLSCREEN | pygame.HWSURFACE | pygame.DOUBLEBUF
            )
        else:
            self._window = pygame.display.set_mode(
                (DEFAULT_W, DEFAULT_H), pygame.RESIZABLE
            )
        pygame.display.set_caption("SnA*KLR")

    def present(self):
        """Mise à l'échelle de la surface logique vers la fenêtre physique."""
        ww, wh = self._window.get_size()
        scaled = pygame.transform.smoothscale(self._logical, (ww, wh))
        self._window.blit(scaled, (0, 0))
        pygame.display.flip()

    def logical_mouse_pos(self) -> tuple:
        ww, wh = self._window.get_size()
        mx, my = pygame.mouse.get_pos()
        lx = int(mx * LOGICAL_W / ww)
        ly = int(my * LOGICAL_H / wh)
        return lx, ly