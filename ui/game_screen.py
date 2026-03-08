"""
ui/game_screen.py
-----------------
Écran de jeu (grille + sidebar). Clavier uniquement.
Tous les raccourcis clavier sont gérés par screen_manager.

Rendu amélioré :
  - Serpent  : segments arrondis + dégradé tête→queue + reflet + yeux
  - Nourriture : cercle avec halo + reflet (aspect fruit)
  - Murs     : blocs 3D avec arête lumineuse haut/gauche + ombre bas/droite
  - Chemin A*: fond semi-transparent + losange central
  - Grille   : cases alternées très subtiles (échiquier discret)
"""

import pygame

from ui.components import (
    C_BG, C_PANEL, C_CARD, C_BORDER, C_TEXT, C_MUTED, C_ACTIVE,
    C_GRID_BG, C_GRID_LINE, C_WALL, C_HEAD, C_BODY, C_FOOD, C_PATH, C_WHITE,
    get_font, draw_text, draw_rect, draw_divider_h,
    draw_section_header, draw_stat_row, draw_progress_bar,
    Button,
)

try:
    from game.settings import GRID_SIZE, UI_SIDEBAR_WIDTH as SIDEBAR_W
except ImportError:
    GRID_SIZE = 25
    SIDEBAR_W = 280

try:
    from game.settings import GridType
except ImportError:
    class GridType:
        SIMPLE    = "SIMPLE"
        OBSTACLES = "OBSTACLES"


# ══════════════════════════════════════════════════════════════════════════════
# UTILITAIRES COULEUR
# ══════════════════════════════════════════════════════════════════════════════

def _lighten(color, amount=40):
    return tuple(min(255, c + amount) for c in color)

def _darken(color, amount=40):
    return tuple(max(0, c - amount) for c in color)


# ══════════════════════════════════════════════════════════════════════════════
# DESSIN — GRILLE
# ══════════════════════════════════════════════════════════════════════════════

def draw_grid_bg(surface, ox, oy, cp):
    """
    Fond de grille avec cases alternées très subtiles (échiquier discret).
    Donne de la profondeur sans être distrayant.
    """
    base = C_GRID_BG
    alt  = _darken(base, 8)
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            color = alt if (row + col) % 2 == 0 else base
            pygame.draw.rect(surface, color,
                             (ox + col * cp, oy + row * cp, cp, cp))


# ══════════════════════════════════════════════════════════════════════════════
# DESSIN — MURS
# ══════════════════════════════════════════════════════════════════════════════

def draw_wall(surface, x, y, cp):
    """
    Bloc mur avec effet 3D :
      - face principale (C_WALL)
      - arête lumineuse haut + gauche (bord clair 2px)
      - ombre bas + droite (bord sombre 2px)
    Donne l'illusion d'un bloc en relief.
    """
    base   = C_WALL
    light  = _lighten(base, 45)
    shadow = _darken(base, 30)

    # Face principale
    pygame.draw.rect(surface, base, (x, y, cp, cp))

    # Arête lumineuse — haut
    pygame.draw.line(surface, light, (x,      y),      (x + cp - 1, y),      2)
    # Arête lumineuse — gauche
    pygame.draw.line(surface, light, (x,      y),      (x,      y + cp - 1), 2)
    # Ombre — bas
    pygame.draw.line(surface, shadow, (x,      y + cp - 1), (x + cp - 1, y + cp - 1), 2)
    # Ombre — droite
    pygame.draw.line(surface, shadow, (x + cp - 1, y), (x + cp - 1, y + cp - 1), 2)


# ══════════════════════════════════════════════════════════════════════════════
# DESSIN — SERPENT
# ══════════════════════════════════════════════════════════════════════════════

def draw_snake(surface, body, ox, oy, cp):
    """
    Serpent avec :
      - segments arrondis (border_radius)
      - dégradé progressif tête (C_HEAD) → queue (C_BODY assombri)
      - contour légèrement plus sombre sur chaque segment
      - reflet blanc translucide en haut de chaque segment
      - yeux sur la tête (2 petits cercles)
    """
    n = len(body)
    if n == 0:
        return

    radius = max(2, cp // 5)
    tail_color = _darken(C_BODY, 25)

    for i, (bx, by) in enumerate(body):
        rx = ox + bx * cp + 1
        ry = oy + by * cp + 1
        rw = cp - 2
        rh = cp - 2

        # Dégradé linéaire tête → queue
        t = i / max(n - 1, 1)
        seg_color = tuple(
            int(C_HEAD[k] * (1 - t) + tail_color[k] * t)
            for k in range(3)
        )

        seg_rect = pygame.Rect(rx, ry, rw, rh)

        # Corps arrondi
        pygame.draw.rect(surface, seg_color, seg_rect, border_radius=radius)

        # Contour sombre
        pygame.draw.rect(surface, _darken(seg_color, 35),
                         seg_rect, 1, border_radius=radius)

        # Reflet blanc en haut du segment
        if rw > 6 and rh > 6:
            hl_h = max(2, rh // 3)
            hl   = pygame.Surface((rw - 4, hl_h), pygame.SRCALPHA)
            hl.fill((255, 255, 255, 50))
            surface.blit(hl, (rx + 2, ry + 2))

    # ── Yeux sur la tête ──
    if n == 0:
        return

    hx, hy = body[0]
    cx = ox + hx * cp + cp // 2
    cy = oy + hy * cp + cp // 2
    eye_r   = max(1, cp // 8)
    eye_off = max(2, cp // 4)

    # Direction de déplacement (tête → 2e segment inversé)
    if n > 1:
        nx, ny = body[1]
        dx, dy = hx - nx, hy - ny
    else:
        dx, dy = 1, 0

    # Perpendiculaire pour écarter les deux yeux
    px, py = -dy, dx

    for sign in (-1, 1):
        ex = cx + int(dx * eye_off * 0.35) + sign * int(px * eye_off * 0.45)
        ey = cy + int(dy * eye_off * 0.35) + sign * int(py * eye_off * 0.45)
        pygame.draw.circle(surface, (255, 255, 255), (ex, ey), eye_r + 1)
        pygame.draw.circle(surface, (15,  15,  15),  (ex, ey), eye_r)


# ══════════════════════════════════════════════════════════════════════════════
# DESSIN — NOURRITURE
# ══════════════════════════════════════════════════════════════════════════════

def draw_food(surface, fx, fy, ox, oy, cp):
    """
    Nourriture en cercle avec :
      - halo coloré semi-transparent autour (anneau doux)
      - corps principal plein (C_FOOD)
      - bord légèrement plus sombre
      - reflet blanc translucide en haut à gauche
    """
    cx     = ox + fx * cp + cp // 2
    cy     = oy + fy * cp + cp // 2
    radius = max(3, cp // 2 - 2)

    # Halo extérieur
    halo_r = radius + max(2, cp // 6)
    halo   = pygame.Surface((halo_r * 2 + 2, halo_r * 2 + 2), pygame.SRCALPHA)
    pygame.draw.circle(halo, (*C_FOOD, 45), (halo_r + 1, halo_r + 1), halo_r)
    surface.blit(halo, (cx - halo_r - 1, cy - halo_r - 1))

    # Corps principal
    pygame.draw.circle(surface, C_FOOD, (cx, cy), radius)

    # Bord sombre
    pygame.draw.circle(surface, _darken(C_FOOD, 45), (cx, cy), radius, 1)

    # Reflet blanc (petit cercle translucide en haut à gauche)
    hl_r = max(1, radius // 3)
    hl_x = cx - radius // 3
    hl_y = cy - radius // 3
    hl   = pygame.Surface((hl_r * 2 + 2, hl_r * 2 + 2), pygame.SRCALPHA)
    pygame.draw.circle(hl, (255, 255, 255, 150), (hl_r + 1, hl_r + 1), hl_r)
    surface.blit(hl, (hl_x - hl_r, hl_y - hl_r))


# ══════════════════════════════════════════════════════════════════════════════
# DESSIN — CHEMIN A*
# ══════════════════════════════════════════════════════════════════════════════

def draw_path_cell(surface, px, py, ox, oy, cp):
    """
    Cellule du chemin A* :
      - fond coloré semi-transparent (C_PATH avec alpha)
      - petit losange central discret
    Reste lisible sans masquer la grille.
    """
    rx = ox + px * cp
    ry = oy + py * cp

    # Fond semi-transparent
    cell = pygame.Surface((cp, cp), pygame.SRCALPHA)
    r_col, g_col, b_col = C_PATH
    cell.fill((r_col, g_col, b_col, 75))
    surface.blit(cell, (rx, ry))

    # Losange central
    cx_ = rx + cp // 2
    cy_ = ry + cp // 2
    d   = max(2, cp // 5)
    pts = [(cx_, cy_ - d), (cx_ + d, cy_), (cx_, cy_ + d), (cx_ - d, cy_)]
    diamond = pygame.Surface((cp, cp), pygame.SRCALPHA)
    local_pts = [(cx_ - rx, cy_ - ry - d),
                 (cx_ - rx + d, cy_ - ry),
                 (cx_ - rx, cy_ - ry + d),
                 (cx_ - rx - d, cy_ - ry)]
    pygame.draw.polygon(diamond, (r_col, g_col, b_col, 160), local_pts)
    surface.blit(diamond, (rx, ry))


# ══════════════════════════════════════════════════════════════════════════════
# GAMESCREEN
# ══════════════════════════════════════════════════════════════════════════════

class GameScreen:
    """
    Renderer principal de l'écran de jeu.
    Les boutons de la sidebar sont purement visuels (indicateurs d'état).
    Les actions sont déclenchées par les callbacks via le clavier dans screen_manager.
    """

    def __init__(self, screen: pygame.Surface,
                 on_toggle_astar=None, on_toggle_rl=None,
                 on_reset=None, on_menu=None, on_fullscreen=None):
        self.screen         = screen
        self.W, self.H      = screen.get_size()
        self._on_astar      = on_toggle_astar or (lambda: None)
        self._on_rl         = on_toggle_rl    or (lambda: None)
        self._on_reset      = on_reset        or (lambda: None)
        self._on_menu       = on_menu         or (lambda: None)
        self._on_fullscreen = on_fullscreen   or (lambda: None)
        self._tick          = 0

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
        sx = self.sidebar_x + 10
        bw = SIDEBAR_W - 20
        bh = 30

        self.btn_manual = Button((sx, 0, bw, bh), "Manual",        font_size=13)
        self.btn_astar  = Button((sx, 0, bw, bh), "A* Algorithm",  font_size=13)
        self.btn_rl     = Button((sx, 0, bw, bh), "Q-Learning",    font_size=13)
        self.btn_simple = Button((sx, 0, bw, bh), "Empty Grid",    font_size=13)
        self.btn_maze   = Button((sx, 0, bw, bh), "Labyrinth",     font_size=13)
        self.btn_reset  = Button((sx, 0, bw, bh), "Reset  [N]",    font_size=13)
        self.btn_menu   = Button((sx, 0, bw, bh), "Menu  [ESC]",   font_size=13)

    # ──────────────────────────────────────────────────────────────────────────
    # Compatibilité screen_manager

    def handle_event(self, event, mode, grid_type):
        pass

    def update(self, mouse_pos=None):
        self._tick += 1

    # ──────────────────────────────────────────────────────────────────────────

    def draw(self, env, grid_type, mode: str = "MANUAL", steps: int = 0):
        self._tick += 1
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

        # 1. Fond cases alternées
        draw_grid_bg(surface, ox, oy, cp)

        # 2. Lignes de grille
        for i in range(GRID_SIZE + 1):
            px = ox + i * cp
            py = oy + i * cp
            pygame.draw.line(surface, C_GRID_LINE, (px, oy), (px, oy + gs))
            pygame.draw.line(surface, C_GRID_LINE, (ox, py), (ox + gs, py))

        # 3. Contour de la zone de jeu
        pygame.draw.rect(surface, C_BORDER, (ox, oy, gs, gs), 2)

        # 4. Murs
        if hasattr(env, 'walls') and env.walls:
            for (wx, wy) in env.walls.positions:
                draw_wall(surface, ox + wx * cp, oy + wy * cp, cp)

        # 5. Chemin A*
        if getattr(env, "auto_mode", False) and hasattr(env, "path") and env.path:
            for (px, py) in env.path:
                draw_path_cell(surface, px, py, ox, oy, cp)

        # 6. Serpent
        body = list(env.snake.body)
        draw_snake(surface, body, ox, oy, cp)

        # 7. Nourriture
        fx, fy = env.food.position()
        draw_food(surface, fx, fy, ox, oy, cp)

        # 8. Label mode au-dessus de la grille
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

        # Fond sidebar + bordure gauche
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

        # KEYBOARD HINTS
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