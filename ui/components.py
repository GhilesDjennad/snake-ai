"""
ui/components.py
----------------
Primitives UI de SnA*KLR — clavier uniquement, style wireframe.

COULEURS :
  Toutes les couleurs sont définies dans game/settings.py (variables UI_*).
  Pour changer le thème, modifiez uniquement game/settings.py.

COMPOSANTS DISPONIBLES :
  Button      — bouton visuel (indicateur actif/inactif)
  MenuItem    — élément de menu navigable au clavier
  draw_text           — texte avec alignement
  draw_text_wrap      — texte avec retour à la ligne
  draw_rect           — rectangle avec contour optionnel
  draw_divider_h      — ligne séparatrice horizontale
  draw_section_header — titre de section en majuscules
  draw_stat_row       — ligne label + valeur
  draw_progress_bar   — barre de progression
  get_font            — police avec cache
"""

import pygame

# ══════════════════════════════════════════════════════════════════════════════
# PALETTE — importée depuis game/settings.py
# ══════════════════════════════════════════════════════════════════════════════

try:
    from game.settings import (
        UI_BG        as C_BG,
        UI_PANEL     as C_PANEL,
        UI_CARD      as C_CARD,
        UI_BORDER    as C_BORDER,
        UI_TEXT      as C_TEXT,
        UI_MUTED     as C_MUTED,
        UI_ACTIVE    as C_ACTIVE,
        UI_WHITE     as C_WHITE,
        UI_GRID_BG   as C_GRID_BG,
        UI_GRID_LINE as C_GRID_LINE,
        UI_WALL      as C_WALL,
        UI_HEAD      as C_HEAD,
        UI_BODY      as C_BODY,
        UI_FOOD      as C_FOOD,
        UI_PATH      as C_PATH,
    )
except ImportError:
    # Valeurs de secours
    C_BG        = ( 10,  12,  26)
    C_PANEL     = ( 16,  18,  36)
    C_CARD      = ( 22,  25,  48)
    C_BORDER    = ( 45,  48,  80)
    C_TEXT      = (230, 232, 245)
    C_MUTED     = (100, 108, 145)
    C_ACTIVE    = (108,  82, 246)
    C_WHITE     = (255, 255, 255)
    C_GRID_BG   = (245, 245, 252)
    C_GRID_LINE = (200, 202, 218)
    C_WALL      = ( 20,  22,  40)
    C_HEAD      = ( 40, 180,  60)
    C_BODY      = ( 55, 195,  75)
    C_FOOD      = (210,  45,  45)
    C_PATH      = (230, 215, 130)


# ══════════════════════════════════════════════════════════════════════════════
# POLICES (avec cache)
# ══════════════════════════════════════════════════════════════════════════════

_font_cache: dict = {}

def get_font(size: int, bold: bool = False) -> pygame.font.Font:
    """Retourne une police mise en cache."""
    key = (size, bold)
    if key not in _font_cache:
        candidates = (
            ["Consolas", "Courier New", "monospace"] if bold
            else ["Segoe UI", "DejaVu Sans", "Arial", "Verdana"]
        )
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
    """
    Dessine du texte avec alignement.
    align : "left" | "center" | "right"
    Retourne la largeur du texte rendu.
    """
    surf = font.render(str(text), True, color)
    x, y = pos
    if align == "center":
        x -= surf.get_width() // 2
    elif align == "right":
        x -= surf.get_width()
    surface.blit(surf, (x, y))
    return surf.get_width()


def draw_text_wrap(surface, text, font, color, x, y, max_width, line_gap=4):
    """
    Texte avec retour à la ligne automatique.
    Retourne la hauteur totale occupée.
    """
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
    """Rectangle plein avec contour optionnel."""
    r = pygame.Rect(rect)
    pygame.draw.rect(surface, color, r)
    if border > 0 and border_color:
        pygame.draw.rect(surface, border_color, r, border)


def draw_divider_h(surface, x1, y, x2, color=None, thickness=1):
    """Ligne séparatrice horizontale."""
    pygame.draw.line(surface, color or C_BORDER, (x1, y), (x2, y), thickness)


# ══════════════════════════════════════════════════════════════════════════════
# BOUTON — affichage uniquement, pas de clic souris
# ══════════════════════════════════════════════════════════════════════════════

class Button:
    """
    Bouton visuel uniquement. Aucune interaction souris.
    active=True  → fond C_ACTIVE + texte noir  (état sélectionné)
    active=False → fond C_CARD  + texte C_TEXT (état normal)
    """

    def __init__(self, rect, label: str, font_size: int = 13):
        self.rect   = pygame.Rect(rect)
        self.label  = label
        self.font   = get_font(font_size, bold=True)
        self.active = False

    def draw(self, surface):
        r = self.rect
        if self.active:
            bg, border_c, text_c = C_ACTIVE, C_WHITE, C_WHITE
        else:
            bg, border_c, text_c = C_CARD, C_BORDER, C_TEXT
        draw_rect(surface, bg, r, border=1, border_color=border_c)
        ty = r.centery - self.font.get_height() // 2
        draw_text(surface, self.label, self.font, text_c,
                  (r.centerx, ty), align="center")


# ══════════════════════════════════════════════════════════════════════════════
# MENU ITEM — élément navigable au clavier
# ══════════════════════════════════════════════════════════════════════════════

class MenuItem:
    """
    Élément de menu. Aucune interaction souris.
    selected=True → fond C_ACTIVE + barre gauche + texte blanc.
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
            bg, border_c, lbl_c, sub_c = C_ACTIVE, C_ACTIVE, C_WHITE, C_PANEL
        else:
            bg, border_c, lbl_c, sub_c = C_CARD, C_BORDER, C_TEXT, C_MUTED

        draw_rect(surface, bg, r, border=1, border_color=border_c)

        # Barre colorée à gauche si sélectionné
        if self.selected:
            pygame.draw.rect(surface, C_WHITE, (r.x, r.y, 4, r.height))

        x_text = r.x + 16
        lbl_y = r.centery - (
            self.font_lbl.get_height() // 2 +
            (self.font_sub.get_height() // 2 + 2 if self.subtitle else 0)
        )
        draw_text(surface, self.label, self.font_lbl, lbl_c, (x_text, lbl_y))

        if self.subtitle:
            sub_y = lbl_y + self.font_lbl.get_height() + 2
            draw_text(surface, self.subtitle, self.font_sub, sub_c, (x_text, sub_y))


# ══════════════════════════════════════════════════════════════════════════════
# PROGRESS BAR
# ══════════════════════════════════════════════════════════════════════════════

def draw_progress_bar(surface, rect, value, max_value):
    """Barre de progression simple."""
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
    """
    Titre de section en majuscules.
    Retourne la nouvelle position Y après le header.
    """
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
    """Ligne 'Label ........... Valeur'."""
    fl = font_label or get_font(13)
    fv = font_value or get_font(13, bold=True)
    draw_text(surface, label, fl, C_MUTED, (x, y))
    draw_text(surface, value, fv, C_TEXT, (x + w, y), align="right")