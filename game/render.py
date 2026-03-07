"""
render.py  (version mise à jour)
---------------------------------
Module de rendu de compatibilité.

Ce fichier est conservé pour la rétrocompatibilité.
Les nouvelles fonctions de rendu sont dans ui/.

Deux usages possibles :

1) Via le nouveau ScreenManager (recommandé) :
   Tout le rendu passe par ui/game_screen.py, ui/menu_screen.py, etc.
   render.py n'est PAS utilisé directement.

2) Utilisation directe de draw_game() / draw_menu() (ancienne API) :
   Ces fonctions sont préservées et redirigent vers les nouveaux modules.
   Utile si du code tiers importe draw_game depuis render.py.

Différences vs ancienne version :
- draw_game() utilise maintenant le nouveau GameScreen renderer
- draw_menu() utilise maintenant le nouveau MenuScreen renderer
- Les couleurs et styles suivent la nouvelle charte graphique
- Une instance partagée _game_screen_instance / _menu_screen_instance
  est créée à la première utilisation (lazy init)
"""

import pygame

# ─── Lazy instances pour la compatibilité ──────────────────────────────────────
_game_screen_instance = None
_menu_screen_instance = None


def _get_game_screen(screen):
    global _game_screen_instance
    if _game_screen_instance is None or _game_screen_instance.screen is not screen:
        from ui.game_screen import GameScreen
        _game_screen_instance = GameScreen(screen)
    return _game_screen_instance


def _get_menu_screen(screen, grid_type=None):
    global _menu_screen_instance
    if _menu_screen_instance is None or _menu_screen_instance.screen is not screen:
        from ui.menu_screen import MenuScreen
        _menu_screen_instance = MenuScreen(screen, grid_type)
        _menu_screen_instance._alpha = 255   # pas de fade pour l'appel direct
        _menu_screen_instance._fade_in = False
    return _menu_screen_instance


# ─── API publique (rétrocompatible) ────────────────────────────────────────────

def draw_game(screen, env, grid_type=None, mode: str = "MANUAL", steps: int = 0):
    """
    Dessine l'écran de jeu complet.

    Compatible avec l'ancienne signature :
        draw_game(screen, env, grid_type, mode)

    Paramètres supplémentaires :
        steps : nombre de pas (optionnel, pour l'affichage)
    """
    try:
        from game.settings import GridType
    except ImportError:
        GridType = None

    if grid_type is None and GridType is not None:
        grid_type = GridType.SIMPLE

    gs = _get_game_screen(screen)
    gs.update(pygame.mouse.get_pos())
    gs.draw(env, grid_type, mode, steps)


def draw_menu(screen, selected: str = "play", grid_type=None):
    """
    Dessine le menu principal.

    Compatible avec l'ancienne signature :
        draw_menu(screen, selected, grid_type)
    """
    try:
        from game.settings import GridType
    except ImportError:
        GridType = None

    if grid_type is None and GridType is not None:
        grid_type = GridType.SIMPLE

    ms = _get_menu_screen(screen, grid_type)

    # Met à jour la sélection pour correspondre à l'état passé en paramètre
    # (compatibilité avec l'ancienne logique de main.py)
    cursor_map = {"play": 0, "settings": 1, "stats": 2, "exit": 3, "grid": 1}
    cursor = cursor_map.get(selected, 0)
    ms._cursor = cursor
    ms._update_selection()

    # Met à jour le type de grille
    if grid_type is not None:
        ms.selected_grid_type = grid_type

    ms.update()
    ms.draw()


# ─── Accès direct aux nouvelles instances ─────────────────────────────────────

def get_game_screen_instance(screen):
    """Retourne l'instance GameScreen (pour accéder aux événements sidebar)."""
    return _get_game_screen(screen)


def get_menu_screen_instance(screen, grid_type=None):
    """Retourne l'instance MenuScreen (pour accéder aux actions)."""
    return _get_menu_screen(screen, grid_type)