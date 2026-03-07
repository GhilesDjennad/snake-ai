import pygame

from ui.components import (
    C_BG, C_CARD, C_BORDER, C_TEXT, C_MUTED,
    get_font, draw_text, draw_text_wrap, draw_rect, draw_divider_h
)
from game.settings import (
    SPLASH_CARD_WIDTH, SPLASH_CARD_HEIGHT,
    SPLASH_CARD_GAP, SPLASH_HINT_OFFSET
)


class SplashScreen:
    """
    done : bool — True quand l'utilisateur appuie sur ENTER ou ESPACE.
    """

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.W, self.H = screen.get_size()
        self.done = False

        self._font_title = get_font(64, bold=True)
        self._font_sub   = get_font(20)
        self._font_desc  = get_font(14)
        self._font_card  = get_font(15, bold=True)
        self._font_cdesc = get_font(12)
        self._font_hint  = get_font(13)

        self._build()

    def _build(self):
        W, H = self.W, self.H
        card_w, card_h = SPLASH_CARD_WIDTH, SPLASH_CARD_HEIGHT
        gap   = SPLASH_CARD_GAP
        total = card_w * 3 + gap * 2
        cx    = (W - total) // 2
        cy    = H // 2 + SPLASH_HINT_OFFSET

        self._cards = [
            {"rect": pygame.Rect(cx,                   cy, card_w, card_h),
             "title": "Manual",      "desc": "Arrow key control."},
            {"rect": pygame.Rect(cx + card_w + gap,    cy, card_w, card_h),
             "title": "A* Search",   "desc": "Optimal pathfinding."},
            {"rect": pygame.Rect(cx + (card_w+gap)*2,  cy, card_w, card_h),
             "title": "Q-Learning",  "desc": "RL reward-based agent."},
        ]
        self._hint_y = cy + card_h + 30

    # ──────────────────────────────────────────────────────────────────────────

    def update(self):
        pass  # aucune souris

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.done = True
        return None

    # ──────────────────────────────────────────────────────────────────────────

    def draw(self):
        s = self.screen
        W, H = self.W, self.H
        s.fill(C_BG)

        # Titre
        title_y = int(H * 0.10)
        draw_text(s, "SnA*KLR", self._font_title, C_TEXT,
                  (W // 2, title_y), align="center")

        # Sous-titre
        sub_y = title_y + self._font_title.get_height() + 10
        draw_text(s, "Visualizing AI Decision-Making Algorithms",
                  self._font_sub, C_MUTED, (W // 2, sub_y), align="center")

        # Description
        desc_y = sub_y + self._font_sub.get_height() + 12
        draw_text(s, "Compare A* pathfinding and Q-Learning RL in real time.",
                  self._font_desc, C_MUTED, (W // 2, desc_y), align="center")

        # Séparateur
        div_y = desc_y + 34
        draw_divider_h(s, W // 2 - 160, div_y, W // 2 + 160, C_BORDER)

        # Cartes
        for card in self._cards:
            r = card["rect"]
            draw_rect(s, C_CARD, r, border=1, border_color=C_BORDER)
            draw_text(s, card["title"], self._font_card, C_TEXT,
                      (r.centerx, r.y + 14), align="center")
            draw_divider_h(s, r.x + 10,
                           r.y + 14 + self._font_card.get_height() + 4,
                           r.right - 10, C_BORDER)
            draw_text_wrap(s, card["desc"], self._font_cdesc, C_MUTED,
                           r.x + 10, r.y + 46, r.width - 20)

        # Hint clavier
        draw_text(s, "Press ENTER or SPACE to start",
                  self._font_hint, C_MUTED, (W // 2, self._hint_y), align="center")
        draw_text(s, "F  —  toggle fullscreen",
                  get_font(11), C_MUTED, (W // 2, self._hint_y + 22), align="center")