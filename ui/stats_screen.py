"""
Dashboard statistiques.

Cette page affiche :
- un résumé des performances A* et RL ;
- un tableau des parties récentes ;
- un scroll clavier / molette pour parcourir toutes les lignes.

Les données affichées proviennent de la base SQLite via :
- database.stats_db.get_stats_summary()
- database.stats_db.get_recent_games()
"""

import pygame

from ui.components import (
    C_BG, C_PANEL, C_CARD, C_BORDER, C_TEXT, C_MUTED, C_ACTIVE, C_WHITE,
    get_font, draw_text, draw_divider_h,
)

# Couleurs spécifiques aux stats
_C_ASTAR = (108, 82, 246)   # violet — A*
_C_RL = (32, 190, 120)      # vert   — RL
_C_OK = (40, 180, 60)       # vert   — statut OK
_C_KO = (210, 55, 55)       # rouge  — statut KO
_C_MANUAL = (200, 160, 40)  # ambre  — Manual


def _lighten(color, amount=40):
    return tuple(min(255, c + amount) for c in color)


def _draw_accent_bar(surface, x, y, w, h, color):
    """Dessine une petite barre colorée servant d'accent visuel."""
    pygame.draw.rect(surface, color, (x, y, w, h), border_radius=2)


def _algo_color(algo: str):
    """Retourne la couleur associée à l'algorithme affiché."""
    a = str(algo).upper()
    if "A*" in a or "ASTAR" in a:
        return _C_ASTAR
    if "RL" in a or "Q-LEARN" in a or "REINF" in a:
        return _C_RL
    return _C_MANUAL


def _status_colors(status: str):
    """Retourne les couleurs et le label du badge de statut."""
    s = str(status).upper()
    if s in ("OK", "✓", "1", "TRUE", "SUCCESS"):
        bg = (*_C_OK, 40)
        text = _C_OK
        label = "OK"
    else:
        bg = (*_C_KO, 40)
        text = _C_KO
        label = "KO"
    return bg, text, label


def _draw_badge(surface, text, font, x, y, bg_color, text_color,
                padding_x=8, padding_y=3, radius=4):
    """
    Dessine un badge arrondi coloré et retourne sa largeur.
    """
    tw = font.size(text)[0]
    bw = tw + padding_x * 2
    bh = font.get_height() + padding_y * 2
    rect = pygame.Rect(x, y, bw, bh)
    pygame.draw.rect(surface, bg_color, rect, border_radius=radius)
    surface.blit(font.render(text, True, text_color), (x + padding_x, y + padding_y))
    return bw


# ============================================================================
# Chargement des données réelles depuis la base
# ============================================================================

def _load_stats():
    """
    Charge les statistiques depuis la base de données.

    Retour :
    --------
    astar_stats : dict
    rl_stats    : dict
    recent_rows : list[dict]

    Important :
    -----------
    Aucun fallback statique n'est utilisé ici.
    Si la base est vide ou inaccessible, on retourne simplement des structures vides.
    """
    try:
        from database.stats_db import get_stats_summary, get_recent_games

        summary = get_stats_summary() or {}
        recent = get_recent_games() or []

        print(f"[DEBUG] stats_screen loaded {len(recent)} recent rows from database")

        return summary.get("A*", {}), summary.get("RL", {}), recent

    except Exception as e:
        print(f"[DEBUG] stats_screen database load error: {e}")
        return {}, {}, []


# ============================================================================
# Constantes du tableau
# ============================================================================

TABLE_COLS = [
    ("#", 40, "center"),
    ("Algorithm", 90, "center"),
    ("Status", 64, "center"),
    ("Steps", 60, "right"),
    ("Time", 55, "right"),
    ("Score", 55, "right"),
    ("Explored", 68, "right"),
]

ROW_H = 28
MAX_ROWS = 10


class StatsScreen:
    """
    Écran des statistiques du jeu.
    """

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.W, self.H = screen.get_size()

        # Offset de scroll du tableau
        self._scroll = 0

        # Polices
        self._font_page = get_font(28, bold=True)
        self._font_sub = get_font(14)
        self._font_card_title = get_font(15, bold=True)
        self._font_card_key = get_font(12)
        self._font_card_val = get_font(20, bold=True)
        self._font_thead = get_font(11, bold=True)
        self._font_trow = get_font(12)
        self._font_badge = get_font(11, bold=True)
        self._font_hint = get_font(11)

        self._load_data()
        self._build()

    def _load_data(self):
        """
        Recharge les données depuis la base et ajuste le scroll si nécessaire.
        """
        self._astar, self._rl, self._rows = _load_stats()

        max_off = max(0, len(self._rows) - MAX_ROWS)
        if self._scroll > max_off:
            self._scroll = max_off
            print(f"[DEBUG] clamp scroll offset to {self._scroll}")

    def _build(self):
        """
        Calcule les positions et dimensions des éléments de l'écran.
        """
        card_w = (self.W - 52) // 2
        card_h = max(len(self._astar), 1) * 44 + 52

        self._card_astar_rect = pygame.Rect(16, 78, card_w, card_h)
        self._card_rl_rect = pygame.Rect(16 + card_w + 20, 78, card_w, card_h)
        self._table_y = 78 + card_h + 20

    def refresh(self):
        """
        Recharge les données et reconstruit le layout.
        À appeler quand on revient sur cette page.
        """
        self._load_data()
        self._build()

    def update(self):
        """Pas de logique animée ici pour l'instant."""
        pass

    def handle_event(self, event):
        """
        Gère les entrées clavier / molette pour la page stats.

        Contrôles :
        - ESC / BACKSPACE : retour menu
        - Flèche bas      : scroll vers le bas
        - Flèche haut     : scroll vers le haut
        - Molette         : scroll vertical
        """
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                return "menu"

            if event.key == pygame.K_DOWN:
                old = self._scroll
                self._scroll = min(
                    self._scroll + 1,
                    max(0, len(self._rows) - MAX_ROWS)
                )
                if self._scroll != old:
                    print(f"[DEBUG] scroll offset -> {self._scroll}")

            if event.key == pygame.K_UP:
                old = self._scroll
                self._scroll = max(0, self._scroll - 1)
                if self._scroll != old:
                    print(f"[DEBUG] scroll offset -> {self._scroll}")

        if event.type == pygame.MOUSEWHEEL:
            old = self._scroll
            self._scroll = max(
                0,
                min(self._scroll - event.y, max(0, len(self._rows) - MAX_ROWS))
            )
            if self._scroll != old:
                print(f"[DEBUG] scroll offset -> {self._scroll}")

        return None

    def draw(self):
        """
        Dessine la page complète.
        """
        s = self.screen
        s.fill(C_BG)

        # Titre
        draw_text(s, "AI Performance Analytics", self._font_page, C_TEXT, (16, 14))

        # Sous-titre
        sub_y = 50
        _draw_accent_bar(s, 16, sub_y, 3, self._font_sub.get_height(), C_ACTIVE)
        draw_text(s, "Statistics from game sessions", self._font_sub, C_MUTED, (24, sub_y))

        # Hint clavier
        draw_text(s, "ESC: back   ↑↓: scroll", self._font_hint, C_MUTED, (self.W - 16, 22), align="right")

        draw_divider_h(s, 16, 74, self.W - 16, C_BORDER)

        # Cartes stats
        self._draw_stat_card(s, self._card_astar_rect, "A* Algorithm", self._astar, _C_ASTAR)
        self._draw_stat_card(s, self._card_rl_rect, "Reinforcement Learning", self._rl, _C_RL)

        # Tableau des épisodes
        self._draw_table(s)

    def _draw_stat_card(self, surface, rect, title, stats, accent_color):
        """
        Dessine une carte de statistiques.
        """
        pygame.draw.rect(surface, C_CARD, rect, border_radius=6)
        pygame.draw.rect(surface, C_BORDER, rect, 1, border_radius=6)

        header_h = 36
        pygame.draw.rect(surface, accent_color, (rect.x, rect.y, rect.width, header_h), border_radius=6)
        pygame.draw.rect(surface, accent_color, (rect.x, rect.y + header_h // 2, rect.width, header_h // 2))

        title_x = rect.x + 12
        title_y = rect.y + (header_h - self._font_card_title.get_height()) // 2
        surface.blit(self._font_card_title.render(title, True, C_WHITE), (title_x, title_y))

        # Si aucune donnée, afficher un message explicite
        if not stats:
            draw_text(surface, "No data available yet", self._font_card_key, C_MUTED, (rect.x + 12, rect.y + header_h + 14))
            return

        y = rect.y + header_h + 8

        for label, value in stats.items():
            if y > rect.y + header_h + 8:
                draw_divider_h(surface, rect.x + 10, y - 2, rect.right - 10, C_BORDER)

            surface.blit(self._font_card_key.render(label, True, C_MUTED), (rect.x + 12, y + 2))

            val_surf = self._font_card_val.render(str(value), True, C_TEXT)
            vx = rect.right - 14 - val_surf.get_width()
            surface.blit(val_surf, (vx, y))

            y += 44

    def _draw_table(self, surface):
        """
        Dessine le tableau scrollable des parties récentes.
        """
        ty = self._table_y
        pad = 16

        # Titre section
        title_font = get_font(14, bold=True)
        draw_text(surface, "Recent Episodes", title_font, C_TEXT, (pad, ty))

        count_f = get_font(12)
        count_s = count_f.render(f"{len(self._rows)} sessions", True, C_MUTED)
        surface.blit(count_s, (pad + title_font.size("Recent Episodes")[0] + 10, ty + 3))
        ty += 24

        table_w = self.W - pad * 2
        vis_h = ROW_H * (MAX_ROWS + 1) + 8

        # Fond du tableau
        pygame.draw.rect(surface, C_CARD, (pad, ty, table_w, vis_h), border_radius=4)
        pygame.draw.rect(surface, C_BORDER, (pad, ty, table_w, vis_h), 1, border_radius=4)

        # En-tête
        thead_h = ROW_H + 2
        pygame.draw.rect(surface, C_PANEL, (pad, ty, table_w, thead_h), border_radius=4)
        pygame.draw.rect(surface, C_PANEL, (pad, ty + thead_h // 2, table_w, thead_h // 2))

        x = pad + 10
        for col_name, col_w, col_align in TABLE_COLS:
            cx = x + (col_w // 2 if col_align == "center" else col_w if col_align == "right" else 0)
            draw_text(surface, col_name, self._font_thead, C_MUTED, (cx, ty + 8), align=col_align)
            x += col_w + 6

        draw_divider_h(surface, pad + 4, ty + thead_h, pad + table_w - 4, C_BORDER)

        # Lignes visibles selon le scroll
        row_y = ty + thead_h + 2
        visible = self._rows[self._scroll:self._scroll + MAX_ROWS]

        if not visible:
            draw_text(surface, "No sessions available", self._font_trow, C_MUTED, (pad + 12, row_y + 6))
            return

        for i, row in enumerate(visible):
            if i % 2 == 0:
                alt_surf = pygame.Surface((table_w - 2, ROW_H), pygame.SRCALPHA)
                alt_surf.fill((*C_BG, 120))
                surface.blit(alt_surf, (pad + 1, row_y))

            x = pad + 10
            algo = str(row.get("algo", "—"))
            status = str(row.get("status", "—"))

            vals = [
                str(row.get("episode", self._scroll + i + 1)),
                algo,
                status,
                str(row.get("steps", "—")),
                str(row.get("time", "—")),
                str(row.get("score", "—")),
                str(row.get("explored", "—")),
            ]

            for j, (col_name, col_w, col_align) in enumerate(TABLE_COLS):
                v = vals[j]
                cy_r = row_y + (ROW_H - self._font_trow.get_height()) // 2

                if col_name == "Algorithm":
                    ac = _algo_color(v)
                    bg_surf = pygame.Surface((col_w, ROW_H - 6), pygame.SRCALPHA)
                    bg_surf.fill((*ac, 35))
                    surface.blit(bg_surf, (x, row_y + 3))

                    _draw_badge(
                        surface,
                        v,
                        self._font_badge,
                        x + (col_w - self._font_badge.size(v)[0] - 16) // 2,
                        row_y + 4,
                        (*ac, 60),
                        _lighten(ac, 60),
                        padding_x=6,
                        padding_y=2,
                        radius=3,
                    )

                elif col_name == "Status":
                    bg_rgba, text_c, label = _status_colors(v)
                    badge_w = self._font_badge.size(label)[0] + 14
                    bx = x + (col_w - badge_w) // 2

                    badge_surf = pygame.Surface((badge_w, ROW_H - 8), pygame.SRCALPHA)
                    badge_surf.fill(bg_rgba)
                    pygame.draw.rect(
                        badge_surf,
                        (*text_c, 120),
                        (0, 0, badge_w, ROW_H - 8),
                        1,
                        border_radius=3,
                    )
                    surface.blit(badge_surf, (bx, row_y + 4))
                    draw_text(surface, label, self._font_badge, text_c, (bx + badge_w // 2, row_y + 6), align="center")

                elif col_name == "Score":
                    draw_text(surface, v, self._font_trow, C_TEXT, (x + col_w, cy_r), align="right")

                else:
                    cx_ = x + (col_w // 2 if col_align == "center" else col_w if col_align == "right" else 0)
                    draw_text(surface, v, self._font_trow, C_TEXT, (cx_, cy_r), align=col_align)

                x += col_w + 6

            draw_divider_h(surface, pad + 6, row_y + ROW_H - 1, pad + table_w - 6, C_BORDER)
            row_y += ROW_H

        # Scrollbar
        if len(self._rows) > MAX_ROWS:
            sb_x = pad + table_w - 7
            sb_y0 = ty + thead_h + 2
            sb_h = ROW_H * MAX_ROWS
            thumb_h = max(20, int(sb_h * MAX_ROWS / len(self._rows)))
            thumb_y = sb_y0 + int((sb_h - thumb_h) * self._scroll / max(1, len(self._rows) - MAX_ROWS))

            pygame.draw.rect(surface, C_BORDER, (sb_x, sb_y0, 5, sb_h), border_radius=3)
            pygame.draw.rect(surface, C_ACTIVE, (sb_x, thumb_y, 5, thumb_h), border_radius=3)