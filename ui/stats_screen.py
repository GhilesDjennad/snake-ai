import pygame

from ui.components import (
    C_BG, C_PANEL, C_CARD, C_BORDER, C_TEXT, C_MUTED, C_ACTIVE, C_WHITE,
    get_font, draw_text, draw_rect, draw_divider_h, draw_section_header
)


def _load_stats():
    """Load real statistics from the SQLite database.

    Returns
    -------
    tuple
        (astar_stats, rl_stats, recent_rows)
        - astar_stats / rl_stats: dictionaries with stringified values to
          display; empty if no data available.
        - recent_rows: list of row dicts as returned by `get_recent_games`.
    """
    try:
        from database.stats_db import get_stats_summary, get_recent_games

        raw_astar, raw_rl = get_stats_summary()
        recent = get_recent_games(limit=12)

        def _format(raw: dict) -> dict:
            if not raw:
                return {}
            runs = raw.get('runs', 0)
            succ = raw.get('successes', 0)
            rate = f"{(succ/runs*100):.1f}%" if runs > 0 else "0%"
            return {
                'Runs': str(runs),
                'Success Rate': rate,
                'Avg Score': f"{raw.get('avg_score',0.0):.2f}",
                'Avg Steps': f"{raw.get('avg_steps',0.0):.2f}",
            }

        return _format(raw_astar), _format(raw_rl), recent
    except Exception:
        # If the database is missing or empty, fall back to no data
        return {}, {}, []


from game.settings import STATS_TABLE_COLS as TABLE_COLS, STATS_ROW_H as ROW_H, STATS_MAX_ROWS as MAX_ROWS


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
        pass  # aucune souris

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

        # if there's no data at all, show a friendly message
        if not self._astar and not self._rl and not self._rows:
            draw_text(s, "No data available yet", self._font_page, C_MUTED,
                      (W // 2, H // 2), align="center")
            return

        # Titre
        draw_text(s, "AI Performance Analytics", self._font_page, C_TEXT, (16, 14))
        draw_text(s, "Statistics from game sessions",
                  self._font_sub, C_MUTED, (16, 50))

        # Hint clavier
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
                str(row.get('id', i + 1)),
                str(row.get('algo', '—')),
                str(row.get('score', '—')),
                str(row.get('steps', '—')),
                str(row.get('grid_type', '—')),
                str(row.get('finished_at') or row.get('started_at') or ''),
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