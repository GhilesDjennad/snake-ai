import pygame

from ui.components import (
    C_BG, C_PANEL, C_CARD, C_BORDER, C_TEXT, C_MUTED, C_ACTIVE,
    C_GRID_BG, C_GRID_LINE, C_WALL, C_HEAD, C_BODY, C_FOOD, C_PATH, C_WHITE,
    get_font, draw_text, draw_rect, draw_divider_h,
    draw_section_header, draw_stat_row, draw_progress_bar,
    Button
)

try:
    from game.settings import GRID_SIZE, GridType
    from game.settings import UI_SIDEBAR_WIDTH as SIDEBAR_W
except ImportError:
    GRID_SIZE = 25
    SIDEBAR_W = 280
    class GridType:
        SIMPLE    = "SIMPLE"
        OBSTACLES = "OBSTACLES"


class GameScreen:
    """
    Renderer de l'écran de jeu.
    draw() est le seul point d'entrée public nécessaire en dehors de __init__.
    """

    def __init__(self, screen: pygame.Surface,
                 on_toggle_astar=None, on_toggle_rl=None,
                 on_reset=None, on_menu=None, on_fullscreen=None):
        self.screen         = screen
        self.W, self.H      = screen.get_size()
        # Les callbacks sont appelés par screen_manager (clavier), pas ici
        self._on_astar      = on_toggle_astar or (lambda: None)
        self._on_rl         = on_toggle_rl    or (lambda: None)
        self._on_reset      = on_reset        or (lambda: None)
        self._on_menu       = on_menu         or (lambda: None)
        self._on_fullscreen = on_fullscreen   or (lambda: None)

        self._init_layout()
        self._init_fonts()
        self._init_buttons()

    # ──────────────────────────────────────────────────────────────────────────

    def _init_layout(self):
        W, H = self.W, self.H
        self.sidebar_x = W - SIDEBAR_W
        avail_w  = self.sidebar_x - 20
        avail_h  = H - 20
        grid_px  = min(avail_w, avail_h)
        self.cell_px = grid_px // GRID_SIZE
        self.grid_px = self.cell_px * GRID_SIZE
        self.grid_ox = (self.sidebar_x - self.grid_px) // 2
        self.grid_oy = (H - self.grid_px) // 2

    def _init_fonts(self):
        self.font_title = get_font(16, bold=True)
        self.font_label = get_font(13)
        self.font_value = get_font(13, bold=True)
        self.font_small = get_font(11)
        self.font_key   = get_font(11, bold=True)

    def _init_buttons(self):
        """
        Les boutons sont uniquement visuels (indicateurs d'état actif).
        Aucun clic souris. Les actions sont déclenchées par le clavier
        dans screen_manager.
        """
        sx = self.sidebar_x + 10
        bw = SIDEBAR_W - 20
        bh = 30

        self.btn_manual = Button((sx, 0, bw, bh), "Manual",       font_size=13)
        self.btn_astar  = Button((sx, 0, bw, bh), "A* Algorithm", font_size=13)
        self.btn_rl     = Button((sx, 0, bw, bh), "Q-Learning",   font_size=13)
        self.btn_simple = Button((sx, 0, bw, bh), "Empty Grid",   font_size=13)
        self.btn_maze   = Button((sx, 0, bw, bh), "Labyrinth",    font_size=13)
        # note: Reset uses N to avoid conflict with RL toggle (R)
        self.btn_reset  = Button((sx, 0, bw, bh), "Reset  [N]",   font_size=13)
        self.btn_menu   = Button((sx, 0, bw, bh), "Menu  [ESC]",  font_size=13)

    # ──────────────────────────────────────────────────────────────────────────
    # Ces méthodes sont conservées pour compatibilité avec screen_manager
    # mais ne font rien côté souris.

    def handle_event(self, event, mode, grid_type):
        pass  # tout est géré dans screen_manager

    def update(self, mouse_pos=None):
        pass  # aucune souris

    # ──────────────────────────────────────────────────────────────────────────

    def draw(self, env, grid_type, mode: str = "MANUAL", steps: int = 0):
        s = self.screen
        s.fill(C_BG)
        self._draw_grid(s, env, mode)
        self._draw_sidebar(s, env, grid_type, mode, steps)

    # ──────────────────────────────────────────────────────────────────────────
    # GRILLE
    # ──────────────────────────────────────────────────────────────────────────

    def _draw_grid(self, surface, env, mode):
        ox = self.grid_ox
        oy = self.grid_oy
        cp = self.cell_px
        gs = self.grid_px

        # Fond + contour
        draw_rect(surface, C_GRID_BG, (ox, oy, gs, gs),
                  border=1, border_color=C_BORDER)

        # Lignes de grille
        for i in range(GRID_SIZE + 1):
            px = ox + i * cp
            py = oy + i * cp
            pygame.draw.line(surface, C_GRID_LINE, (px, oy), (px, oy + gs))
            pygame.draw.line(surface, C_GRID_LINE, (ox, py), (ox + gs, py))

        # Murs
        if hasattr(env, 'walls') and env.walls:
            for (wx, wy) in env.walls.positions:
                pygame.draw.rect(surface, C_WALL,
                                 (ox + wx * cp, oy + wy * cp, cp, cp))

        # Chemin A*
        if getattr(env, "auto_mode", False) and hasattr(env, "path") and env.path:
            for (px, py) in env.path:
                pygame.draw.rect(surface, C_PATH,
                                 (ox + px * cp + 1, oy + py * cp + 1, cp - 2, cp - 2))

        # Serpent
        body = list(env.snake.body)
        for i, (bx, by) in enumerate(body):
            color = C_HEAD if i == 0 else C_BODY
            pygame.draw.rect(surface, color,
                             (ox + bx * cp + 1, oy + by * cp + 1, cp - 2, cp - 2))

        # Nourriture
        fx, fy = env.food.position()
        pygame.draw.rect(surface, C_FOOD,
                         (ox + fx * cp + 2, oy + fy * cp + 2, cp - 4, cp - 4))

        # Label mode
        mode_f = get_font(12, bold=True)
        draw_text(surface, f"Mode: {mode}", mode_f, C_MUTED,
                  (ox, oy - mode_f.get_height() - 4))

    # ──────────────────────────────────────────────────────────────────────────
    # SIDEBAR
    # ──────────────────────────────────────────────────────────────────────────

    def _draw_sidebar(self, surface, env, grid_type, mode, steps):
        sx  = self.sidebar_x
        SW  = SIDEBAR_W
        H   = self.H
        pad = 10

        # Fond + bordure gauche
        draw_rect(surface, C_PANEL, (sx, 0, SW, H))
        pygame.draw.line(surface, C_BORDER, (sx, 0), (sx, H), 1)

        y = 10

        # Titre
        draw_text(surface, "SnA*KLR", self.font_title, C_TEXT,
                  (sx + SW // 2, y), align="center")
        y += self.font_title.get_height() + 6
        draw_divider_h(surface, sx + pad, y, sx + SW - pad, C_BORDER)
        y += 8

        # CONTROL MODE
        y = draw_section_header(surface, "Control Mode", sx + pad, y)
        for btn, bmode in [(self.btn_manual, "MANUAL"),
                           (self.btn_astar,  "A*"),
                           (self.btn_rl,     "RL")]:
            btn.rect.y = y
            btn.active = (mode == bmode)
            btn.draw(surface)
            y += btn.rect.height + 4

        y += 4
        draw_divider_h(surface, sx + pad, y, sx + SW - pad, C_BORDER)
        y += 8

        # ENVIRONMENT
        y = draw_section_header(surface, "Environment", sx + pad, y)
        try:
            from game.settings import GridType as GT
            is_simple = (grid_type == GT.SIMPLE)
        except Exception:
            is_simple = True

        self.btn_simple.rect.y = y
        self.btn_simple.active = is_simple
        self.btn_simple.draw(surface)
        y += self.btn_simple.rect.height + 4

        self.btn_maze.rect.y = y
        self.btn_maze.active = not is_simple
        self.btn_maze.draw(surface)
        y += self.btn_maze.rect.height + 4

        y += 4
        draw_divider_h(surface, sx + pad, y, sx + SW - pad, C_BORDER)
        y += 8

        # ACTIONS
        y = draw_section_header(surface, "Actions", sx + pad, y)
        self.btn_reset.rect.y = y
        self.btn_reset.active = False
        self.btn_reset.draw(surface)
        y += self.btn_reset.rect.height + 4

        self.btn_menu.rect.y = y
        self.btn_menu.active = False
        self.btn_menu.draw(surface)
        y += self.btn_menu.rect.height + 4

        y += 4
        draw_divider_h(surface, sx + pad, y, sx + SW - pad, C_BORDER)
        y += 8

        # INFORMATION
        y = draw_section_header(surface, "Information", sx + pad, y)
        score = getattr(env, 'score', 0)

        for label, value in [("Score", str(score)),
                              ("Moves", str(steps)),
                              ("Algo",  mode)]:
            draw_stat_row(surface, label, value,
                          sx + pad, y, SW - pad * 2,
                          self.font_label, self.font_value)
            y += 20

        y += 4
        draw_progress_bar(surface, (sx + pad, y, SW - pad * 2, 8), score, 50)
        y += 16

        draw_divider_h(surface, sx + pad, y, sx + SW - pad, C_BORDER)
        y += 8

        # KEYBOARD
        if y + 110 < H:
            y = draw_section_header(surface, "Keyboard", sx + pad, y)
            for key, desc in [
                ("Arrows", "Move"),
                ("A",      "Toggle A*"),
                ("R",      "Toggle RL"),
                ("ESC",    "Menu"),
                ("F",      "Fullscreen"),
            ]:
                self._key_hint(surface, key, desc, sx + pad, y, SW - pad * 2)
                y += 18

    def _key_hint(self, surface, key, desc, x, y, max_w):
        ks = self.font_key.render(key, True, C_WHITE)
        kw = ks.get_width() + 8
        kh = ks.get_height() + 2
        draw_rect(surface, C_CARD, (x, y, kw, kh), border=1, border_color=C_BORDER)
        surface.blit(ks, (x + 4, y + 1))
        ds = self.font_small.render(desc, True, C_MUTED)
        surface.blit(ds, (x + kw + 6, y + 2))