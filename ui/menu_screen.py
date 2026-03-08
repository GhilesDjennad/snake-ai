"""
ui/menu_screen.py
-----------------
Menu principal. Clavier uniquement.
UP / DOWN pour naviguer, ENTER pour sélectionner.
F pour toggle plein écran.
"""

import pygame

from ui.components import (
    C_BG, C_CARD, C_BORDER, C_TEXT, C_MUTED,
    get_font, draw_text, draw_rect, draw_divider_h,
    MenuItem,
)

try:
    from game.settings import GridType
except ImportError:
    class GridType:
        SIMPLE    = "SIMPLE"
        OBSTACLES = "OBSTACLES"


class MenuScreen:
    """
    action : str | None  — "play" | "stats" | "exit" | None
    selected_grid_type   — GridType courant (toggle via Settings + ENTER)
    """

    ITEMS = [
        ("play",     "Play",       "Launch a new game session"),
        ("settings", "Settings",   "Toggle grid type"),
        ("stats",    "Statistics", "View AI performance analytics"),
        ("exit",     "Exit",       "Quit the application"),
    ]

    def __init__(self, screen: pygame.Surface, selected_grid_type=None):
        self.screen = screen
        self.W, self.H = screen.get_size()

        try:
            from game.settings import GridType as GT
            self.selected_grid_type = selected_grid_type or GT.SIMPLE
        except ImportError:
            self.selected_grid_type = "SIMPLE"

        self.action  = None
        self._cursor = 0

        self._font_title = get_font(52, bold=True)
        self._font_sub   = get_font(16)
        self._font_hint  = get_font(12)

        self._build()

    def _build(self):
        W, H = self.W, self.H
        card_w  = min(440, W - 80)
        card_h  = 62
        gap     = 8
        total_h = len(self.ITEMS) * card_h + (len(self.ITEMS) - 1) * gap
        start_y = H // 2 - total_h // 2 + 40

        self._items = []
        for i, (key, label, subtitle) in enumerate(self.ITEMS):
            x    = (W - card_w) // 2
            y    = start_y + i * (card_h + gap)
            item = MenuItem((x, y, card_w, card_h), label, subtitle, font_size=20)
            self._items.append((key, item))

        self._update_subtitles()
        self._sync_selection()

    def _sync_selection(self):
        for i, (_, item) in enumerate(self._items):
            item.selected = (i == self._cursor)

    def _update_subtitles(self):
        try:
            from game.settings import GridType as GT
            gn = "Simple" if self.selected_grid_type == GT.SIMPLE else "Labyrinth"
        except Exception:
            gn = str(self.selected_grid_type)
        for key, item in self._items:
            if key == "settings":
                item.subtitle = f"Current: {gn}"

    def reset(self):
        self.action = None

    # ──────────────────────────────────────────────────────────────────────────

    def update(self):
        pass

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return None

        if event.key == pygame.K_UP:
            self._cursor = (self._cursor - 1) % len(self._items)
            self._sync_selection()
        elif event.key == pygame.K_DOWN:
            self._cursor = (self._cursor + 1) % len(self._items)
            self._sync_selection()
        elif event.key == pygame.K_RETURN:
            self._trigger(self._cursor)

        return None

    def _trigger(self, index: int):
        key, _ = self._items[index]
        if key == "settings":
            try:
                from game.settings import GridType as GT
                self.selected_grid_type = (
                    GT.OBSTACLES if self.selected_grid_type == GT.SIMPLE else GT.SIMPLE
                )
            except ImportError:
                self.selected_grid_type = (
                    "OBSTACLES" if self.selected_grid_type == "SIMPLE" else "SIMPLE"
                )
            self._update_subtitles()
        else:
            self.action = key

    # ──────────────────────────────────────────────────────────────────────────

    def draw(self):
        s = self.screen
        W, H = self.W, self.H
        s.fill(C_BG)

        # Titre
        title_y = 44
        draw_text(s, "SnA*KLR", self._font_title, C_TEXT,
                  (W // 2, title_y), align="center")

        sub_y = title_y + self._font_title.get_height() + 6
        draw_text(s, "AI Snake — Algorithm Visualizer",
                  self._font_sub, C_MUTED, (W // 2, sub_y), align="center")

        draw_divider_h(s, W // 2 - 120, sub_y + 26, W // 2 + 120, C_BORDER)

        # Items
        for _, item in self._items:
            item.draw(s)

        # Info bas
        try:
            from game.settings import GridType as GT
            gn = "SIMPLE" if self.selected_grid_type == GT.SIMPLE else "OBSTACLES"
        except Exception:
            gn = str(self.selected_grid_type)

        info_y = H - 36
        draw_text(s,
                  f"Grid: {gn}   |   UP/DOWN: navigate   ENTER: select   F: fullscreen",
                  self._font_hint, C_MUTED, (W // 2, info_y), align="center")