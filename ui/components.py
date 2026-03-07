"""
ui/components.py  — Wireframe Edition (clavier uniquement)
===========================================================
Primitives UI minimalistes. Aucune souris, aucun bouton fullscreen.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PERSONNALISATION DES COULEURS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Modifiez uniquement la section PALETTE ci-dessous.

  C_BG        fond global
  C_PANEL     fond des panneaux / sidebar
  C_CARD      fond des boutons et cartes
  C_BORDER    couleur des contours
  C_TEXT      texte principal
  C_MUTED     texte secondaire / labels
  C_ACTIVE    élément actif / sélectionné
  C_WHITE     blanc pur

  C_GRID_BG   fond de la zone de jeu
  C_GRID_LINE lignes de la grille
  C_WALL      murs du labyrinthe
  C_HEAD      tête du serpent
  C_BODY      corps du serpent
  C_FOOD      nourriture
  C_PATH      chemin A*
"""

import pygame

# =============================================================================
# Colour palette is now centralized in game.settings.  UI modules import
# the values below via aliases (C_*) so the rest of the code remains
# unchanged.  To modify the colours, edit the constants in
# `game/settings.py` under the "UI constants" section.
# =============================================================================

from game.settings import (
    UI_BG, UI_PANEL, UI_CARD, UI_BORDER, UI_TEXT, UI_MUTED, UI_ACTIVE, UI_WHITE,
    UI_GRID_BG, UI_GRID_LINE, UI_WALL, UI_HEAD, UI_BODY, UI_FOOD, UI_PATH,
)

# keep the original names for backwards compatibility within ui/*.py
C_BG        = UI_BG
C_PANEL     = UI_PANEL
C_CARD      = UI_CARD
C_BORDER    = UI_BORDER
C_TEXT      = UI_TEXT
C_MUTED     = UI_MUTED
C_ACTIVE    = UI_ACTIVE
C_WHITE     = UI_WHITE

C_GRID_BG   = UI_GRID_BG
C_GRID_LINE = UI_GRID_LINE
C_WALL      = UI_WALL
C_HEAD      = UI_HEAD
C_BODY      = UI_BODY
C_FOOD      = UI_FOOD
C_PATH      = UI_PATH


# ══════════════════════════════════════════════════════════════════════════════
# POLICES
# ══════════════════════════════════════════════════════════════════════════════

_font_cache: dict = {}

def get_font(size: int, bold: bool = False) -> pygame.font.Font:
    key = (size, bold)
    if key not in _font_cache:
        candidates = (["Consolas", "Courier New", "monospace"] if bold
                      else ["Segoe UI", "DejaVu Sans", "Arial", "Verdana"])
        font = None
        for name in candidates:
            try:
                f = pygame.font.SysFont(name, size, bold=bold)
                if f:
                    font = f
                    break
            except Exception:
                pass
        _font_cache[key] = font or pygame.font.SysFont(None, size)
    return _font_cache[key]


# ══════════════════════════════════════════════════════════════════════════════
# TEXTE
# ══════════════════════════════════════════════════════════════════════════════

def draw_text(surface, text, font, color, pos, align="left"):
    surf = font.render(str(text), True, color)
    x, y = pos
    if align == "center":
        x -= surf.get_width() // 2
    elif align == "right":
        x -= surf.get_width()
    surface.blit(surf, (x, y))
    return surf.get_width()


def draw_text_wrap(surface, text, font, color, x, y, max_width, line_gap=4):
    words = text.split()
    line  = ""
    cy    = y
    lh    = font.get_height() + line_gap
    for word in words:
        test = (line + " " + word).strip()
        if font.size(test)[0] <= max_width:
            line = test
        else:
            if line:
                surface.blit(font.render(line, True, color), (x, cy))
                cy += lh
            line = word
    if line:
        surface.blit(font.render(line, True, color), (x, cy))
        cy += lh
    return cy - y


# ══════════════════════════════════════════════════════════════════════════════
# RECTANGLES
# ══════════════════════════════════════════════════════════════════════════════

def draw_rect(surface, color, rect, border=0, border_color=None):
    r = pygame.Rect(rect)
    pygame.draw.rect(surface, color, r)
    if border > 0 and border_color:
        pygame.draw.rect(surface, border_color, r, border)


def draw_divider_h(surface, x1, y, x2, color=None, thickness=1):
    pygame.draw.line(surface, color or C_BORDER, (x1, y), (x2, y), thickness)


# ══════════════════════════════════════════════════════════════════════════════
# BOUTON — affichage uniquement, pas de clic souris
# ══════════════════════════════════════════════════════════════════════════════

class Button:
    """
    Bouton visuel uniquement.
    active=True  → fond C_ACTIVE + texte noir  (état sélectionné/actif)
    active=False → fond C_CARD  + texte C_TEXT (état normal)
    Aucune interaction souris.
    """

    def __init__(self, rect, label: str, font_size: int = 13):
        self.rect   = pygame.Rect(rect)
        self.label  = label
        self.font   = get_font(font_size, bold=True)
        self.active = False

    def draw(self, surface):
        r = self.rect
        if self.active:
            bg, border_c, text_c = C_ACTIVE, C_WHITE, C_BG
        else:
            bg, border_c, text_c = C_CARD, C_BORDER, C_TEXT
        draw_rect(surface, bg, r, border=1, border_color=border_c)
        ty = r.centery - self.font.get_height() // 2
        draw_text(surface, self.label, self.font, text_c,
                  (r.centerx, ty), align="center")


# ══════════════════════════════════════════════════════════════════════════════
# MENU ITEM — élément de menu navigable au clavier
# ══════════════════════════════════════════════════════════════════════════════

class MenuItem:
    """
    Élément de menu principal.
    selected=True → fond C_ACTIVE + barre gauche + texte noir.
    Aucune interaction souris.
    """

    def __init__(self, rect, label: str, subtitle: str = "", font_size: int = 22):
        self.rect     = pygame.Rect(rect)
        self.label    = label
        self.subtitle = subtitle
        self.selected = False
        self.font_lbl = get_font(font_size, bold=True)
        self.font_sub = get_font(13)

    def draw(self, surface):
        r = self.rect
        if self.selected:
            bg, border_c, lbl_c, sub_c = C_ACTIVE, C_WHITE, C_BG, C_PANEL
        else:
            bg, border_c, lbl_c, sub_c = C_CARD, C_BORDER, C_TEXT, C_MUTED

        draw_rect(surface, bg, r, border=1, border_color=border_c)

        if self.selected:
            pygame.draw.rect(surface, C_BG, (r.x, r.y, 4, r.height))

        x_text = r.x + 16
        lbl_y  = r.centery - (self.font_lbl.get_height() // 2 +
                               (self.font_sub.get_height() // 2 + 2
                                if self.subtitle else 0))
        draw_text(surface, self.label, self.font_lbl, lbl_c, (x_text, lbl_y))

        if self.subtitle:
            sub_y = lbl_y + self.font_lbl.get_height() + 2
            draw_text(surface, self.subtitle, self.font_sub, sub_c, (x_text, sub_y))


# ══════════════════════════════════════════════════════════════════════════════
# PROGRESS BAR
# ══════════════════════════════════════════════════════════════════════════════

def draw_progress_bar(surface, rect, value, max_value):
    r = pygame.Rect(rect)
    draw_rect(surface, C_CARD, r, border=1, border_color=C_BORDER)
    if max_value > 0 and value > 0:
        fw = max(2, int(r.width * min(value / max_value, 1.0)))
        pygame.draw.rect(surface, C_ACTIVE, (r.x, r.y, fw, r.height))


# ══════════════════════════════════════════════════════════════════════════════
# SECTION HEADER
# ══════════════════════════════════════════════════════════════════════════════

_font_section = None

def draw_section_header(surface, title: str, x: int, y: int) -> int:
    global _font_section
    if _font_section is None:
        _font_section = get_font(11, bold=True)
    surf = _font_section.render(title.upper(), True, C_MUTED)
    surface.blit(surf, (x, y))
    return y + surf.get_height() + 4


# ══════════════════════════════════════════════════════════════════════════════
# STAT ROW
# ══════════════════════════════════════════════════════════════════════════════

def draw_stat_row(surface, label, value, x, y, w, font_label=None, font_value=None):
    fl = font_label or get_font(13)
    fv = font_value or get_font(13, bold=True)
    draw_text(surface, label, fl, C_MUTED, (x, y))
    draw_text(surface, value, fv, C_TEXT,  (x + w, y), align="right")