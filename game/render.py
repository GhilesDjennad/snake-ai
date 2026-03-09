import pygame

_game_screen_instance = None
_menu_screen_instance = None


def _get_game_screen(screen):
    """
    Retourne l'instance de GameScreen associée à la surface donnée.

    Si aucune instance n'existe encore, ou si la surface `screen` a changé,
    une nouvelle instance est créée.

    Parameters
    ----------
    screen : pygame.Surface
        La surface principale sur laquelle le jeu est dessiné.

    Returns
    -------
    GameScreen
        L'instance de l'écran de jeu.
    """
    global _game_screen_instance

    # On recrée l'écran uniquement s'il n'existe pas encore ou si la fenêtre/surface a changé.
    if _game_screen_instance is None or _game_screen_instance.screen is not screen:
        from ui.game_screen import GameScreen
        _game_screen_instance = GameScreen(screen)

    return _game_screen_instance


def _get_menu_screen(screen, grid_type=None):
    """
    Retourne l'instance de MenuScreen associée à la surface donnée.

    Si aucune instance n'existe encore, ou si la surface `screen` a changé,
    une nouvelle instance est créée.

    Parameters
    ----------
    screen : pygame.Surface
        La surface principale sur laquelle le menu est dessiné.

    grid_type : optional
        Type de grille à transmettre au menu lors de son initialisation.

    Returns
    -------
    MenuScreen
        L'instance de l'écran de menu.
    """
    global _menu_screen_instance

    # Même logique que pour l'écran de jeu :
    # on réutilise l'instance existante tant que la surface est la même.
    if _menu_screen_instance is None or _menu_screen_instance.screen is not screen:
        from ui.menu_screen import MenuScreen
        _menu_screen_instance = MenuScreen(screen, grid_type)
        _menu_screen_instance._alpha = 255
        _menu_screen_instance._fade_in = False

    return _menu_screen_instance


# Ces fonctions exposent une interface proche de l'ancien système de rendu, afin d'éviter de devoir modifier tout le code existant immédiatement.

def draw_game(screen, env, grid_type=None, mode: str = "MANUAL", steps: int = 0):
    """
    Dessine l'écran de jeu complet.

    Cette fonction conserve une compatibilité avec l'ancienne signature :
        draw_game(screen, env, grid_type, mode)

    Le paramètre `steps` a été ajouté pour permettre l'affichage d'informations
    supplémentaires sans casser les anciens appels.

    Parameters
    ----------
    screen : pygame.Surface
        Surface principale de rendu.

    env : object
        Environnement du jeu contenant l'état courant
        (serpent, nourriture, obstacles, score, etc.).

    grid_type : optional
        Type de grille utilisé pour la partie.
        Si non fourni, on essaye d'utiliser GridType.SIMPLE.

    mode : str, default="MANUAL"
        Mode de jeu actuel (par exemple : "MANUAL", "A*", "RL").

    steps : int, default=0
        Nombre de pas effectués pendant la partie.
    """
    try:
        from game.settings import GridType
    except ImportError:
        GridType = None

    # Si aucun type de grille n'a été fourni, on prend la grille simple par défaut.
    if grid_type is None and GridType is not None:
        grid_type = GridType.SIMPLE

    # Récupération de l'instance écran de jeu.
    gs = _get_game_screen(screen)

    # Mise à jour éventuelle d'éléments interactifs liés à la souris
    # avant le rendu.
    gs.update(pygame.mouse.get_pos())

    # Dessin complet de l'écran de jeu.
    gs.draw(env, grid_type, mode, steps)


def draw_menu(screen, selected: str = "play", grid_type=None):
    """
    Dessine le menu principal.

    Cette fonction reste compatible avec l'ancienne signature :
        draw_menu(screen, selected, grid_type)

    Parameters
    ----------
    screen : pygame.Surface
        Surface principale de rendu.

    selected : str, default="play"
        Élément actuellement sélectionné dans l'ancien système de menu.
        Exemples : "play", "settings", "stats", "exit", "grid".

    grid_type : optional
        Type de grille actuellement sélectionné.
        Si non fourni, on essaye d'utiliser GridType.SIMPLE.
    """
    try:
        # Import local pour rester flexible et éviter de casser le module
        # si la structure de projet change.
        from game.settings import GridType
    except ImportError:
        GridType = None

    # Valeur par défaut si aucun type de grille n'est fourni.
    if grid_type is None and GridType is not None:
        grid_type = GridType.SIMPLE

    # Récupération de l'instance écran de menu.
    ms = _get_menu_screen(screen, grid_type)

    cursor_map = {
        "play": 0,
        "settings": 1,
        "stats": 2,
        "exit": 3,
        "grid": 1,  # "grid" est redirigé vers la zone settings/config
    }

    cursor = cursor_map.get(selected, 0)
    ms._cursor = cursor
    ms._update_selection()

    # Mise à jour du type de grille affiché dans le menu si fourni.
    if grid_type is not None:
        ms.selected_grid_type = grid_type

    # Mise à jour interne de l'écran puis rendu.
    ms.update()
    ms.draw()

def get_game_screen_instance(screen):
    """
    Retourne l'instance GameScreen correspondant à la surface donnée.

    Utile pour accéder directement aux fonctionnalités spécifiques
    de l'écran de jeu (par exemple événements sidebar ou boutons).

    Parameters
    ----------
    screen : pygame.Surface
        Surface principale de rendu.

    Returns
    -------
    GameScreen
        L'instance courante de l'écran de jeu.
    """
    return _get_game_screen(screen)


def get_menu_screen_instance(screen, grid_type=None):
    """
    Retourne l'instance MenuScreen correspondant à la surface donnée.

    Utile pour accéder directement aux actions ou états internes du menu.

    Parameters
    ----------
    screen : pygame.Surface
        Surface principale de rendu.

    grid_type : optional
        Type de grille à transmettre si une nouvelle instance doit être créée.

    Returns
    -------
    MenuScreen
        L'instance courante de l'écran de menu.
    """
    return _get_menu_screen(screen, grid_type)