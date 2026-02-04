import pygame
from game.environment import Environment
from game.settings import WINDOW_SIZE, FPS, GridType
from game.render import draw_game, draw_menu

pygame.init()
screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption("Snake AI Game")
clock = pygame.time.Clock()

selected_grid_type = GridType.SIMPLE

# États
in_menu = True
running = True
menu_selected = "play"
env = None
player_action = (1, 0)

while running:
    clock.tick(FPS)

    # Gestion des événements
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if in_menu:
                # Navigation dans le menu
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
                        # Lancer le jeu avec le type de grille sélectionné
                        env = Environment(grid_type=selected_grid_type)
                        player_action = (1, 0)
                        in_menu = False
                    elif menu_selected == "grid":
                        # Toggle le type de grille
                        if selected_grid_type == GridType.SIMPLE:
                            selected_grid_type = GridType.OBSTACLES
                        else:
                            selected_grid_type = GridType.SIMPLE
                    else:
                        running = False
            else:
                # En jeu
                # Contrôles manuels
                if not env.auto_mode:
                    direction_map = {
                        pygame.K_UP: (0, -1),
                        pygame.K_DOWN: (0, 1),
                        pygame.K_LEFT: (-1, 0),
                        pygame.K_RIGHT: (1, 0)
                    }
                    if event.key in direction_map:
                        player_action = direction_map[event.key]
                        env.started = True

                # Toggle auto/manuel
                if event.key == pygame.K_a:
                    env.toggle_mode()
                    if not env.auto_mode:
                        # Quand on quitte le mode auto on garde la direction actuelle
                        player_action = env.last_action
                    else:
                        env.started = True
                
                # Retour au menu (ESC)
                if event.key == pygame.K_ESCAPE:
                    in_menu = True
                    env = None

    # -------------------------
    # Logique du jeu
    # -------------------------
    if not in_menu and env is not None:
        if env.started:
            # Exécuter un step
            if env.auto_mode:
                env.step()
            else:
                env.step(player_action)

            # Vérifier si le jeu est terminé
            if env.done:
                print(f"Game Over | Score: {env.score}")
                # Retour au menu
                in_menu = True
                env = None

    if in_menu:
        draw_menu(screen, selected=menu_selected, grid_type=selected_grid_type)
    else:
        if env is not None:
            draw_game(screen, env)

    pygame.display.flip()

pygame.quit()