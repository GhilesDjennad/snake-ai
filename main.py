import pygame

from game.environment import Environment
from game.render import draw_game, draw_menu

from game.rl_environment import RLEnvironment
from ai.rl_controller import RLController
from game.settings import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, GridType

from stats_db import start_game, end_game

pygame.init()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Snake AI Game")
clock = pygame.time.Clock()

selected_grid_type = GridType.SIMPLE

# États
in_menu = True
running = True
menu_selected = "play"
env = None

# DB session
session = None
steps_in_game = 0

player_action = (1, 0)

# RL mode (exclusif avec A*)
rl_enabled = False
rl_env = None
rl_controller = None


def reset_modes():
    global rl_enabled, rl_env, rl_controller
    rl_enabled = False
    rl_env = None
    rl_controller = None


def current_algo(env, rl_enabled: bool) -> str:
    if env is None:
        return "MANUAL"
    if rl_enabled:
        return "RL"
    if env.auto_mode:
        return "A*"
    return "MANUAL"


def close_session_if_needed(final_score: int = 0):
    """Sauvegarde en base si une session est ouverte."""
    global session, steps_in_game
    if session is not None:
        try:
            end_game(session, final_score=final_score, steps=steps_in_game)
        except Exception as e:
            print(f"⚠️ DB end_game error: {e}")
        session = None


while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            # si on quitte en plein jeu, on sauvegarde quand même
            if env is not None and session is not None:
                close_session_if_needed(final_score=env.score)
            running = False

        if event.type == pygame.KEYDOWN:
            if in_menu:
                # Menu navigation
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
                        # démarrer une nouvelle partie
                        env = Environment(grid_type=selected_grid_type)
                        player_action = (1, 0)
                        in_menu = False

                        # DB: nouvelle session
                        steps_in_game = 0
                        grid_name = "SIMPLE" if selected_grid_type == GridType.SIMPLE else "OBSTACLES"
                        session = start_game(grid_type=grid_name, algo="MANUAL")

                        reset_modes()

                    elif menu_selected == "grid":
                        selected_grid_type = (
                            GridType.OBSTACLES
                            if selected_grid_type == GridType.SIMPLE
                            else GridType.SIMPLE
                        )
                    else:
                        # quitter depuis le menu
                        running = False

            else:
                # In game
                if env is None:
                    continue

                # Manual controls only if neither A* nor RL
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

                # A => toggle A* (exclusive)
                if event.key == pygame.K_a:
                    if env.auto_mode:
                        # disable A* => manual
                        env.auto_mode = False
                        player_action = env.last_action
                        if session:
                            session.algo = "MANUAL"
                    else:
                        # enable A* => disable RL
                        reset_modes()
                        env.auto_mode = True
                        env.started = True
                        if session:
                            session.algo = "A*"

                # R => toggle RL (exclusive)
                if event.key == pygame.K_r:
                    if rl_enabled:
                        # disable RL => manual
                        reset_modes()
                        player_action = env.last_action
                        if session:
                            session.algo = "MANUAL"
                    else:
                        # enable RL => disable A*
                        env.auto_mode = False

                        try:
                            rl_env = RLEnvironment(grid_type=selected_grid_type, max_steps=5000)
                            rl_env.env = env  # reuse current game env
                            rl_controller = RLController("q_table_best.pkl")
                            rl_enabled = True
                            env.started = True
                            if session:
                                session.algo = "RL"
                        except FileNotFoundError as e:
                            print(f"⚠️ {e}")
                            reset_modes()
                            if session:
                                session.algo = "MANUAL"

                # ESC => back to menu (sauvegarde la partie en DB)
                if event.key == pygame.K_ESCAPE:
                    close_session_if_needed(final_score=env.score)

                    in_menu = True
                    env = None
                    reset_modes()

    # -------------------------
    # Game logic
    # -------------------------
    if (not in_menu) and (env is not None) and env.started:
        if rl_enabled and rl_env is not None and rl_controller is not None:
            player_action = rl_controller.next_move(rl_env)
            env.step(player_action)
        elif env.auto_mode:
            env.step()
        else:
            env.step(player_action)

        # DB: compter les pas
        steps_in_game += 1

        if env.done:
            print(f"Game Over | Score: {env.score}")

            # DB: sauvegarder la partie
            close_session_if_needed(final_score=env.score)

            in_menu = True
            env = None
            reset_modes()

    # -------------------------
    # Render
    # -------------------------
    if in_menu:
        draw_menu(screen, selected=menu_selected, grid_type=selected_grid_type)
    else:
        if env is not None:
            current_mode = current_algo(env, rl_enabled)
            draw_game(screen, env, grid_type=selected_grid_type, mode=current_mode)

    pygame.display.flip()

pygame.quit()
