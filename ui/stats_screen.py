"""
ui/stats_screen.py
------------------
Dashboard statistiques. Clavier uniquement.
UP/DOWN pour scroller le tableau.
ESC ou BACKSPACE pour revenir au menu.
"""

import pygame

from ui.components import (
    C_BG, C_PANEL, C_CARD, C_BORDER, C_TEXT, C_MUTED, C_ACTIVE, C_WHITE,
    get_font, draw_text, draw_rect, draw_divider_h, draw_section_header,
)


def _load_stats():
    try:
        from database.stats_db import get_stats_summary, get_recent_games
        summary = get_stats_summary()
        recent  = get_recent_games(limit=12)
        return summary.get("A*", {}), summary.get("RL", {}), recent
    except Exception:
        pass

    # Données de démonstration si la DB n'est pas disponible
    astar = {"Success Rate": "87%", "Avg Steps": "142",
             "Avg Time": "0.4s",   "Avg Score": "18"}
    rl    = {"Success Rate": "73%", "Avg Steps": "198",
             "Avg Time": "0.9s",   "Avg Score": "12"}
    rows  = [
        {"episode":1,"algo":"A*",    "status":"OK","steps":120,"time":"0.3s","score":22,"explored":"65%"},
        {"episode":2,"algo":"RL",    "status":"OK","steps":210,"time":"1.1s","score":15,"explored":"48%"},
        {"episode":3,"algo":"MANUAL","status":"KO","steps":88, "time":"4.2s","score":7, "explored":"30%"},
        {"episode":4,"algo":"A*",    "status":"OK","steps":135,"time":"0.4s","score":20,"explored":"70%"},
        {"episode":5,"algo":"RL",    "status":"KO","steps":320,"time":"2.0s","score":9, "explored":"55%"},
        {"episode":6,"algo":"A*",    "status":"OK","steps":142,"time":"0.4s","score":21,"explored":"68%"},
        {"episode":7,"algo":"RL",    "status":"OK","steps":180,"time":"0.8s","score":14,"explored":"52%"},
        {"episode":8,"algo":"MANUAL","status":"OK","steps":95, "time":"3.5s","score":11,"explored":"38%"},
    ]
    return astar, rl, rows


TABLE_COLS = [
    ("#",        40,  "center"),
    ("Algorithm",80,  "center"),
    ("Status",   50,  "center"),
    ("Steps",    60,  "right"),
    ("Time",     55,  "right"),
    ("Score",    55,  "right"),
    ("Explored", 65,  "right"),
]
ROW_H    = 26
MAX_ROWS = 10


class StatsScreen:

    def __init__(self, screen: pygame.Surface):
        self.screen  = screen
        self.W, self.H = screen.get_size()
        self._scroll = 0

        self._font_page       = get_font(28, bold=True)
        self._font_sub        = get_font(14)
        self._font_card_title = get_font(15, bold=True)
        self._font_card_key   = get_font(13)
        self._font_card_val   = get_font(13, bold=True)
        self._font_thead      = get_font(12, bold=True)
        self._font_trow       = get_font(12)
        self._font_hint       = get_font(11)

        self._load_data()
        self._build()

    def _load_data(self):
        self._astar, self._rl, self._rows = _load_stats()

    def _build(self):
        W = self.W
        card_w  = (W - 52) // 2
        card_h  = len(self._astar) * 28 + 46
        self._card_astar_rect = pygame.Rect(16, 78, card_w, card_h)
        self._card_rl_rect    = pygame.Rect(16 + card_w + 20, 78, card_w, card_h)
        self._table_y         = 78 + card_h + 20

    def refresh(self):
        self._load_data()
        self._build()

    # ──────────────────────────────────────────────────────────────────────────

    def update(self):
        pass

    def handle_event(self, event):
        """Retourne "menu" ou None."""
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                return "menu"
            if event.key == pygame.K_DOWN:
                self._scroll = min(self._scroll + 1,
                                   max(0, len(self._rows) - MAX_ROWS))
            if event.key == pygame.K_UP:
                self._scroll = max(0, self._scroll - 1)

        if event.type == pygame.MOUSEWHEEL:
            self._scroll = max(0, min(self._scroll - event.y,
                                      max(0, len(self._rows) - MAX_ROWS)))
        return None

    # ──────────────────────────────────────────────────────────────────────────

    def draw(self):
        s = self.screen
        W, H = self.W, self.H
        s.fill(C_BG)

        # Titre
        draw_text(s, "AI Performance Analytics", self._font_page, C_TEXT, (16, 14))
        draw_text(s, "Statistics from game sessions",
                  self._font_sub, C_MUTED, (16, 50))

        # Hint
        draw_text(s, "ESC: back   UP/DOWN: scroll table",
                  self._font_hint, C_MUTED, (W - 16, 22), align="right")

        draw_divider_h(s, 16, 74, W - 16, C_BORDER)

        # Cartes stats
        self._draw_stat_card(s, self._card_astar_rect,
                             "A* Algorithm", self._astar)
        self._draw_stat_card(s, self._card_rl_rect,
                             "Reinforcement Learning", self._rl)

        # Tableau
        self._draw_table(s)

    # ──────────────────────────────────────────────────────────────────────────

    def _draw_stat_card(self, surface, rect, title, stats):
        r = rect
        draw_rect(surface, C_CARD, r, border=1, border_color=C_BORDER)

        header_h = 32
        draw_rect(surface, C_PANEL,
                  pygame.Rect(r.x, r.y, r.width, header_h),
                  border=1, border_color=C_BORDER)
        draw_text(surface, title, self._font_card_title, C_TEXT,
                  (r.centerx, r.y + 7), align="center")

        y = r.y + header_h + 10
        for label, value in stats.items():
            draw_text(surface, label, self._font_card_key, C_MUTED, (r.x + 12, y))
            draw_text(surface, str(value), self._font_card_val, C_TEXT,
                      (r.right - 12, y), align="right")
            y += 28
            draw_divider_h(surface, r.x + 8, y - 4, r.right - 8, C_BORDER)

    # ──────────────────────────────────────────────────────────────────────────

    def _draw_table(self, surface):
        W   = self.W
        ty  = self._table_y
        pad = 16

        draw_text(surface, "Recent Episodes",
                  get_font(14, bold=True), C_TEXT, (pad, ty))
        ty += 22

        table_w = W - pad * 2
        vis_h   = ROW_H * (MAX_ROWS + 1) + 8
        draw_rect(surface, C_CARD, (pad, ty, table_w, vis_h),
                  border=1, border_color=C_BORDER)

        # En-tête
        draw_rect(surface, C_PANEL,
                  pygame.Rect(pad, ty, table_w, ROW_H + 2),
                  border=1, border_color=C_BORDER)

        x = pad + 8
        for col_name, col_w, col_align in TABLE_COLS:
            cx = x + (col_w // 2 if col_align == "center"
                      else col_w if col_align == "right" else 0)
            draw_text(surface, col_name, self._font_thead, C_MUTED,
                      (cx, ty + 6), align=col_align)
            x += col_w + 6

        draw_divider_h(surface, pad + 4, ty + ROW_H + 2,
                       pad + table_w - 4, C_BORDER)

        row_y   = ty + ROW_H + 4
        visible = self._rows[self._scroll: self._scroll + MAX_ROWS]

        for i, row in enumerate(visible):
            if i % 2 == 0:
                pygame.draw.rect(surface, C_BG,
                                 (pad + 1, row_y, table_w - 2, ROW_H))

            x = pad + 8
            vals = [
                str(row.get("episode", i + 1)),
                str(row.get("algo",     "—")),
                str(row.get("status",   "—")),
                str(row.get("steps",    "—")),
                str(row.get("time",     "—")),
                str(row.get("score",    "—")),
                str(row.get("explored", "—")),
            ]

            for j, (col_name, col_w, col_align) in enumerate(TABLE_COLS):
                v  = vals[j]
                c  = (C_TEXT if col_name != "Status"
                      else (C_TEXT if v in ("OK", "✓", "1", "True") else C_MUTED))
                cx = x + (col_w // 2 if col_align == "center"
                           else col_w if col_align == "right" else 0)
                ty_r = row_y + (ROW_H - self._font_trow.get_height()) // 2
                draw_text(surface, v, self._font_trow, c, (cx, ty_r), align=col_align)
                x += col_w + 6

            row_y += ROW_H

        # Scrollbar
        if len(self._rows) > MAX_ROWS:
            sb_x  = pad + table_w - 6
            sb_y0 = ty + ROW_H + 4
            sb_h  = ROW_H * MAX_ROWS
            th    = max(16, int(sb_h * MAX_ROWS / len(self._rows)))
            ty_sb = sb_y0 + int(sb_h * self._scroll /
                                 max(1, len(self._rows) - MAX_ROWS))
            pygame.draw.rect(surface, C_BORDER, (sb_x, sb_y0, 4, sb_h))
            pygame.draw.rect(surface, C_ACTIVE,  (sb_x, ty_sb, 4, th))