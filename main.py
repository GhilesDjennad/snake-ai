import pygame
from ui.screen_manager import ScreenManager

try:
    from game.settings import FPS
except ImportError:
    FPS = 15

pygame.init()
pygame.display.set_caption("SnA*KLR — AI Snake Visualizer")

clock   = pygame.time.Clock()
manager = ScreenManager(clock)
manager.run()