"""
ui/screen_manager.py
--------------------
Gestionnaire central. Clavier uniquement. Aucune souris.

Raccourcis globaux :
  F        → toggle fullscreen (depuis tous les écrans)
  ENTER    → valider (splash, menu)
  UP/DOWN  → naviguer (menu, stats)
  Arrows   → déplacer le serpent (mode Manual)
  A        → toggle A* (jeu)
  R        → toggle RL (jeu)  N         reset / nouvelle partie (jeu)  ESC      → retour menu (depuis le jeu ou les stats)
"""

import pygame
from enum import Enum, auto

from ui.display_manager import DisplayManager
from ui.splash_screen   import SplashScreen
from ui.menu_screen     import MenuScreen
from ui.game_screen     import GameScreen
from ui.stats_screen    import StatsScreen

# audio helpers (loaded once via main.init_sounds)
from ui.sound_manager import play_click, play_eat, play_game_over

try:
    from game.settings import GridType, FPS
except ImportError:
    FPS = 15
    class GridType:
        SIMPLE    = "SIMPLE"
        OBSTACLES = "OBSTACLES"


class ScreenState(Enum):
    SPLASH = auto()
    MENU   = auto()
    GAME   = auto()
    STATS  = auto()


class ScreenManager:

    def __init__(self, clock: pygame.time.Clock):
        self.clock   = clock
        self.dm      = DisplayManager()
        self.surface = self.dm.get_surface()
        self.state   = ScreenState.SPLASH
        self.running = True

        self._env           = None
        self._session       = None
        self._steps         = 0
        self._player_action = (1, 0)
        self._rl_enabled    = False
        self._rl_env        = None
        self._rl_controller = None
        self._rl_debug      = False

        try:
            from game.settings import GridType as GT
            self._grid = GT.SIMPLE
        except ImportError:
            self._grid = "SIMPLE"

        self.splash  = SplashScreen(self.surface)
        self.menu    = MenuScreen(self.surface, self._grid)
        self.stats   = StatsScreen(self.surface)
        self.game_ui = GameScreen(
            self.surface,
            on_toggle_astar = self._toggle_astar,
            on_toggle_rl    = self._toggle_rl,
            on_reset        = self._reset_game,
            on_menu         = self._go_menu,
            on_fullscreen   = self._toggle_fullscreen,
        )

    # ──────────────────────────────────────────────────────────────────────────
    # BOUCLE PRINCIPALE
    # ──────────────────────────────────────────────────────────────────────────

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            events = pygame.event.get()

            # feedback sonore pour chaque pression de touche
            for event in events:
                if event.type == pygame.KEYDOWN:
                    play_click()
                if event.type == pygame.QUIT:
                    self._handle_quit()
                # Raccourci fullscreen global — touche F depuis n'importe quel écran
                if event.type == pygame.KEYDOWN and event.key == pygame.K_f:
                    self._toggle_fullscreen()

            if self.state == ScreenState.SPLASH:
                self._tick_splash(events)
            elif self.state == ScreenState.MENU:
                self._tick_menu(events)
            elif self.state == ScreenState.GAME:
                self._tick_game(events)
            elif self.state == ScreenState.STATS:
                self._tick_stats(events)

            self.dm.present()

        pygame.quit()

    # ──────────────────────────────────────────────────────────────────────────
    # TICKS PAR ÉTAT
    # ──────────────────────────────────────────────────────────────────────────

    def _tick_splash(self, events):
        for event in events:
            self.splash.handle_event(event)
        self.splash.update()
        self.splash.draw()
        if self.splash.done:
            self._go_menu()

    def _tick_menu(self, events):
        for event in events:
            self.menu.handle_event(event)
        self.menu.update()
        self.menu.draw()

        if self.menu.action == "play":
            self.menu.action = None
            self._grid = self.menu.selected_grid_type
            self._start_game()
        elif self.menu.action == "stats":
            self.menu.action = None
            self._go_stats()
        elif self.menu.action == "exit":
            self.running = False

    def _tick_game(self, events):
        env = self._env
        if env is None:
            self._go_menu()
            return

        # si l'environnement était déjà terminé (possible en sortie directe), jouer son et revenir
        if env.done:
            play_game_over()
            self._close_session(env.score)
            self._go_menu()
            return

        # sauvegarde du score pour détecter une "manger"
        old_score = env.score if env is not None else 0

        for event in events:
            self._handle_game_keys(event)

        if env.started:
            if self._rl_enabled and self._rl_env and self._rl_controller:
                self._player_action = self._rl_controller.next_move(self._rl_env)
                env.step(self._player_action)
            elif env.auto_mode:
                env.step()
            else:
                env.step(self._player_action)

            self._steps += 1

            # si le score a augmenté, jouer son "eat"
            if env.score > old_score:
                play_eat()

            if env.done:
                play_game_over()
                print(f"Game Over | Score: {env.score}")
                self._close_session(env.score)
                self._go_menu()
                return

        self.game_ui.draw(env, self._grid, self._current_mode(), self._steps)

    def _handle_game_keys(self, event):
        env = self._env
        if env is None or event.type != pygame.KEYDOWN:
            return

        # Déplacement manuel
        if not env.auto_mode and not self._rl_enabled:
            dirs = {
                pygame.K_UP:    (0, -1),
                pygame.K_DOWN:  (0,  1),
                pygame.K_LEFT:  (-1, 0),
                pygame.K_RIGHT: (1,  0),
            }
            if event.key in dirs:
                self._player_action = dirs[event.key]
                env.started = True
                if self._session:
                    self._session.algo = "MANUAL"

        if event.key == pygame.K_a:
            self._toggle_astar()
        # toggle RL stays on R as before
        if event.key == pygame.K_r:
            self._toggle_rl()
        # new reset binding on N (avoids conflict with R)
        if event.key == pygame.K_n:
            self._reset_game()
        if event.key == pygame.K_ESCAPE:
            self._go_menu()

    def _tick_stats(self, events):
        for event in events:
            action = self.stats.handle_event(event)
            if action == "menu":
                self._go_menu()
                return
        self.stats.update()
        self.stats.draw()

    # ──────────────────────────────────────────────────────────────────────────
    # TRANSITIONS
    # ──────────────────────────────────────────────────────────────────────────

    def _go_menu(self):
        if self._env is not None:
            self._close_session(getattr(self._env, 'score', 0))
        self._env = None
        self._reset_modes()
        self.menu.reset()
        self.state = ScreenState.MENU

    def _go_stats(self):
        self.stats.refresh()
        self.state = ScreenState.STATS

    def _start_game(self):
        try:
            from game.environment import Environment
            from database.stats_db import start_game
            try:
                from game.settings import GridType as GT
                gn = "SIMPLE" if self._grid == GT.SIMPLE else "OBSTACLES"
            except Exception:
                gn = "SIMPLE"
            self._env           = Environment(grid_type=self._grid)
            self._player_action = (1, 0)
            self._steps         = 0
            self._session       = start_game(grid_type=gn, algo="MANUAL")
            self._reset_modes()
            self.state          = ScreenState.GAME
        except Exception as e:
            print(f"[ScreenManager] Could not start game: {e}")
            self.state = ScreenState.MENU

    # ──────────────────────────────────────────────────────────────────────────
    # FULLSCREEN
    # ──────────────────────────────────────────────────────────────────────────

    def _toggle_fullscreen(self):
        self.dm.toggle_fullscreen()

    # ──────────────────────────────────────────────────────────────────────────
    # MODES
    # ──────────────────────────────────────────────────────────────────────────

    def _toggle_astar(self):
        env = self._env
        if env is None:
            return
        if env.auto_mode:
            env.auto_mode = False
            self._player_action = getattr(env, 'last_action', (1, 0))
            if self._session:
                self._session.algo = "MANUAL"
        else:
            self._reset_modes()
            env.auto_mode = True
            env.started   = True
            if self._session:
                self._session.algo = "A*"

    def _toggle_rl(self):
        env = self._env
        if env is None:
            return
        if self._rl_enabled:
            self._reset_modes()
            self._player_action = getattr(env, 'last_action', (1, 0))
            if self._session:
                self._session.algo = "MANUAL"
        else:
            env.auto_mode = False
            try:
                from game.rl_environment import RLEnvironment
                from ai.rl_controller import RLController
                self._rl_env = RLEnvironment(
                    grid_type=self._grid, max_steps=5000, debug=self._rl_debug)
                self._rl_env.env = env
                self._rl_controller = RLController(
                    grid_type=self._grid, debug=self._rl_debug)
                self._rl_enabled = True
                env.started = True
                if self._session:
                    self._session.algo = "RL"
            except FileNotFoundError as e:
                print(f"[RL] Model not found: {e}")
                self._reset_modes()
            except Exception as e:
                print(f"[RL] Error: {e}")
                self._reset_modes()

    def _reset_game(self):
        self._close_session(getattr(self._env, 'score', 0) if self._env else 0)
        self._start_game()

    def _reset_modes(self):
        self._rl_enabled    = False
        self._rl_env        = None
        self._rl_controller = None

    def _close_session(self, final_score=0):
        if self._session is not None:
            try:
                from database.stats_db import end_game
                end_game(self._session, final_score=final_score, steps=self._steps)
            except Exception as e:
                print(f"[DB] end_game error: {e}")
            self._session = None

    def _current_mode(self) -> str:
        env = self._env
        if env is None:
            return "MANUAL"
        if self._rl_enabled:
            return "RL"
        if getattr(env, 'auto_mode', False):
            return "A*"
        return "MANUAL"

    def _handle_quit(self):
        if self._env is not None and self._session is not None:
            self._close_session(final_score=self._env.score)
        self.running = False