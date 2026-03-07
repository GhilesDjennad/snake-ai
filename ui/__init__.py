"""
ui/__init__.py
--------------
Package UI de SnA*KLR.

Expose le ScreenManager comme point d'entrée principal.
"""

from ui.screen_manager import ScreenManager, ScreenState

__all__ = ["ScreenManager", "ScreenState"]