import pygame

from game.settings import (
    UI_LOGICAL_W as LOGICAL_W,
    UI_LOGICAL_H as LOGICAL_H,
    UI_DEFAULT_W as DEFAULT_W,
    UI_DEFAULT_H as DEFAULT_H,
)

# Dimensions logiques (résolution de référence) are now defined in settings.py
# so that they are centralized with other UI constants.

class DisplayManager:
    """
    Gère la fenêtre et la mise à l'échelle de la surface logique.

    Usage :
        dm = DisplayManager()
        # Boucle :
        surface = dm.get_surface()   # surface logique sur laquelle dessiner
        dm.present()                 # blit + flip vers la fenêtre physique
        # Toggle :
        dm.toggle_fullscreen()
    """

    def __init__(self, title: str = "SnA*KLR — AI Snake Visualizer"):
        self.title      = title
        self._fullscreen = False
        self._logical   = pygame.Surface((LOGICAL_W, LOGICAL_H))
        self._window    = None
        self._create_window()

    # ──────────────────────────────────────────────────────────────────────────

    def _create_window(self):
        flags = pygame.RESIZABLE
        if self._fullscreen:
            flags = pygame.FULLSCREEN | pygame.HWSURFACE | pygame.DOUBLEBUF
            info  = pygame.display.Info()
            size  = (info.current_w, info.current_h)
        else:
            size = (DEFAULT_W, DEFAULT_H)

        self._window = pygame.display.set_mode(size, flags)
        pygame.display.set_caption(self.title)

    def toggle_fullscreen(self):
        self._fullscreen = not self._fullscreen
        pygame.display.quit()
        pygame.display.init()
        self._create_window()

    @property
    def is_fullscreen(self) -> bool:
        return self._fullscreen

    def get_surface(self) -> pygame.Surface:
        """Retourne la surface logique sur laquelle tous les écrans dessinent."""
        return self._logical

    def get_logical_size(self):
        return (LOGICAL_W, LOGICAL_H)

    def get_window_size(self):
        return self._window.get_size()

    def present(self):
        """
        Met à l'échelle la surface logique vers la fenêtre physique
        (smoothscale = interpolation bilinéaire, rendu net).
        """
        ww, wh = self._window.get_size()
        # Conserver le ratio
        ratio  = min(ww / LOGICAL_W, wh / LOGICAL_H)
        scaled_w = int(LOGICAL_W * ratio)
        scaled_h = int(LOGICAL_H * ratio)
        offset_x = (ww - scaled_w) // 2
        offset_y = (wh - scaled_h) // 2

        # Fond noir pour les bandes letterbox
        self._window.fill((0, 0, 0))

        scaled = pygame.transform.smoothscale(self._logical, (scaled_w, scaled_h))
        self._window.blit(scaled, (offset_x, offset_y))
        pygame.display.flip()

    def logical_mouse_pos(self) -> tuple:
        """
        Convertit la position souris physique en coordonnées logiques.
        Indispensable pour que les clics fonctionnent en plein écran.
        """
        mx, my = pygame.mouse.get_pos()
        ww, wh = self._window.get_size()
        ratio  = min(ww / LOGICAL_W, wh / LOGICAL_H)
        scaled_w = int(LOGICAL_W * ratio)
        scaled_h = int(LOGICAL_H * ratio)
        offset_x = (ww - scaled_w) // 2
        offset_y = (wh - scaled_h) // 2
        lx = int((mx - offset_x) / ratio)
        ly = int((my - offset_y) / ratio)
        return (lx, ly)

    def translate_event_pos(self, event):
        """
        Retourne la position logique pour un événement souris.
        Si l'event n'a pas de pos, retourne None.
        """
        if hasattr(event, 'pos'):
            mx, my = event.pos
            ww, wh = self._window.get_size()
            ratio  = min(ww / LOGICAL_W, wh / LOGICAL_H)
            scaled_w = int(LOGICAL_W * ratio)
            scaled_h = int(LOGICAL_H * ratio)
            offset_x = (ww - scaled_w) // 2
            offset_y = (wh - scaled_h) // 2
            lx = int((mx - offset_x) / ratio)
            ly = int((my - offset_y) / ratio)
            return (lx, ly)
        return None