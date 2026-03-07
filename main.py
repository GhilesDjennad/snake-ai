"""
Point d'entrée du jeu.

Ce script gère :
---------------
1) La fenêtre Pygame (initialisation, events, FPS, rendu)
2) Un menu simple :
   - Play
   - Grid (SIMPLE | OBSTACLES)
   - Exit
3) Les modes de jeu (exclusifs) :
   - MANUAL  : contrôle clavier
   - A*      : auto_mode dans Environment
   - RL      : Q-Learning via RLController + RLEnvironment
4) La persistance des statistiques dans SQLite :
   - start_game(...) au début
   - end_game(...) à la fin (ou si on quitte / ESC)

Raccourcis clavier en jeu :
--------------------------
- Flèches : contrôle manuel (si A* et RL désactivés)
- A       : active/désactive A* (exclusif avec RL)
- R       : active/désactive RL (exclusif avec A*)
- ESC     : retour menu + sauvegarde stats

Notes :
-------
- Le mode RL nécessite une Q-table déjà entraînée :
  models/q_table_simple.pkl ou models/q_table_maze.pkl
  (sinon FileNotFoundError -> retour en MANUAL)

- Le compteur steps_in_game sert aux statistiques (DB).
"""

import pygame

from game.environment import Environment
from game.render import draw_game, draw_menu

from game.rl_environment import RLEnvironment
from ai.rl_controller import RLController
from game.settings import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, GridType

from database.stats_db import start_game, end_game


# ==================================================
# Pygame init
# ==================================================
pygame.init()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Snake AI Game")
clock = pygame.time.Clock()

# ==================================================
# Paramètres / état global
# ==================================================
selected_grid_type = GridType.SIMPLE

# États d'UI
in_menu = True
running = True
menu_selected = "play"

# Environnement de jeu (créé quand on lance "Play")
env = None

# DB session + métriques
session = None
steps_in_game = 0

# Direction manuelle courante (dx, dy)
player_action = (1, 0)

# RL mode (exclusif avec A*)
rl_enabled = False
rl_env = None
rl_controller = None
# Debug flag pour le mode RL (peut être activé si besoin de traces)
rl_debug = False

# (Compare mode removed – only Manual, A*, RL now)


def reset_modes():
    """
    Désactive proprement le mode RL (et ses objets).
    Utilisé quand on :
    - repasse en manuel
    - active A*
    - quitte la partie / revient au menu
    """
    global rl_enabled, rl_env, rl_controller
    rl_enabled = False
    rl_env = None
    rl_controller = None


def current_algo(env, rl_enabled: bool) -> str:
    """
    Retourne une chaîne "mode" utilisée pour l'affichage.

    Priorité :
    - RL si activé
    - A* si env.auto_mode
    - sinon MANUAL
    """
    if env is None:
        return "MANUAL"
    if rl_enabled:
        return "RL"
    if env.auto_mode:
        return "A*"
    return "MANUAL"


def close_session_if_needed(final_score: int = 0):
    """
    Termine et sauvegarde la session DB si elle existe.

    Pourquoi ?
    ----------
    On peut quitter la partie de plusieurs façons :
    - Game Over (env.done)
    - ESC (retour menu)
    - fermeture de la fenêtre (QUIT)

    Dans tous les cas, si une session est ouverte, on la clôture.
    """
    global session, steps_in_game
    if session is not None:
        try:
            end_game(session, final_score=final_score, steps=steps_in_game)
        except Exception as e:
            # Ne pas planter le jeu à cause d'un souci DB
            print(f"DB end_game error: {e}")
        session = None


# ==================================================
# Boucle principale
# ==================================================
while running:
    clock.tick(FPS)

    # ==================================================
    # Gestion des events
    # ==================================================
    for event in pygame.event.get():
        # Fermeture de la fenêtre
        if event.type == pygame.QUIT:
            # Si on quitte en plein jeu, sauvegarder la session
            if env is not None and session is not None:
                close_session_if_needed(final_score=env.score)
            running = False

        if event.type == pygame.KEYDOWN:
            # ==================================================
            # MENU
            # ==================================================
            if in_menu:
                # Navigation menu (PLAY / GRID / EXIT)
                if event.key == pygame.K_UP:
                    if menu_selected == "exit":
                        menu_selected = "grid"
                    elif menu_selected == "grid":
                        menu_selected = "play"

                elif event.key == pygame.K_DOWN:
                    if menu_selected == "play":
                        menu_selected = "grid"
                    elif menu_selected == "grid":
                        menu_selected = "exit"

                elif event.key == pygame.K_RETURN:
                    if menu_selected == "play":
                        # --- Démarrer une nouvelle partie ---
                        env = Environment(grid_type=selected_grid_type)
                        player_action = (1, 0)
                        in_menu = False

                        # --- DB : nouvelle session ---
                        steps_in_game = 0
                        grid_name = "SIMPLE" if selected_grid_type == GridType.SIMPLE else "OBSTACLES"
                        session = start_game(grid_type=grid_name, algo="MANUAL")

                        # --- reset modes (A* off, RL off) ---
                        reset_modes()

                    elif menu_selected == "grid":
                        # Toggle type de grille
                        selected_grid_type = (
                            GridType.OBSTACLES
                            if selected_grid_type == GridType.SIMPLE
                            else GridType.SIMPLE
                        )

                    else:
                        # Quitter depuis le menu
                        running = False

            # ==================================================
            # IN GAME
            # ==================================================
            else:
                if env is None:
                    continue

                # --------- Contrôle manuel (uniquement si A* et RL off) ---------
                if (not env.auto_mode) and (not rl_enabled):
                    direction_map = {
                        pygame.K_UP: (0, -1),
                        pygame.K_DOWN: (0, 1),
                        pygame.K_LEFT: (-1, 0),
                        pygame.K_RIGHT: (1, 0),
                    }
                    if event.key in direction_map:
                        player_action = direction_map[event.key]
                        env.started = True
                        if session:
                            session.algo = "MANUAL"

                # --------- Touche A : toggle A* (exclusif avec RL) ---------
                if event.key == pygame.K_a:
                    if env.auto_mode:
                        # Désactiver A* => retour manuel
                        env.auto_mode = False
                        player_action = env.last_action
                        if session:
                            session.algo = "MANUAL"
                    else:
                        # Activer A* => désactiver RL
                        reset_modes()
                        env.auto_mode = True
                        env.started = True
                        if session:
                            session.algo = "A*"

                # --------- Touche R : toggle RL (exclusif avec A*) ---------
                if event.key == pygame.K_r:
                    if rl_enabled:
                        # Désactiver RL => retour manuel
                        reset_modes()
                        player_action = env.last_action
                        if session:
                            session.algo = "MANUAL"
                    else:
                        # Activer RL => désactiver A*
                        env.auto_mode = False

                        try:
                            # Créer l'environnement RL
                            rl_env = RLEnvironment(grid_type=selected_grid_type, max_steps=5000, debug=rl_debug)

                            # on rattache l'environnement RL au même "env" de jeu
                            # pour que les mouvements RL agissent dans la partie en cours.
                            rl_env.env = env

                            # Charger le modèle RL correspondant au type de grille
                            rl_controller = RLController(grid_type=selected_grid_type, debug=rl_debug)
                            rl_enabled = True

                            env.started = True
                            if session:
                                session.algo = "RL"

                        except FileNotFoundError as e:
                            # Si le modèle n'existe pas, on refuse RL et on revient en manuel
                            print(f"{e}")
                            reset_modes()
                            if session:
                                session.algo = "MANUAL"

                # --------- ESC : retour menu + sauvegarde DB ---------
                if event.key == pygame.K_ESCAPE:
                    close_session_if_needed(final_score=env.score)
                    in_menu = True
                    env = None
                    reset_modes()

    # ==================================================
    # Logique du jeu
    # ==================================================
    if (not in_menu) and (env is not None) and env.started:
        if rl_enabled and rl_env is not None and rl_controller is not None:
            # Mode RL : action choisie par l'agent
            player_action = rl_controller.next_move(rl_env)
            env.step(player_action)

        elif env.auto_mode:
            # Mode A* : env.step() calcule lui-même la direction via A*
            env.step()

        else:
            # Mode manuel : appliquer la direction choisie par le joueur
            env.step(player_action)

        # DB : compter les pas
        steps_in_game += 1

        # Fin de partie
        if env.done:
            print(f"Game Over | Score: {env.score}")

            # DB : sauvegarder la partie
            close_session_if_needed(final_score=env.score)

            # Retour menu
            in_menu = True
            env = None
            reset_modes()

    # ==================================================
    # Rendu (menu ou jeu)
    # ==================================================
    if in_menu:
        draw_menu(screen, selected=menu_selected, grid_type=selected_grid_type)
    else:
        if env is not None:
            current_mode = current_algo(env, rl_enabled)
            draw_game(screen, env, grid_type=selected_grid_type, mode=current_mode)

    pygame.display.flip()

pygame.quit()
