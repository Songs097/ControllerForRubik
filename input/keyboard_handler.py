import pygame
from typing import Dict

class KeyboardHandler:
    """
    Handles keyboard and mouse input using pygame.
    """
    def __init__(self):
        self.keys_pressed = {}
        self.mouse_rel = (0, 0)
        self.mouse_pressed = (False, False, False)

    def update(self):
        self.keys_pressed = pygame.key.get_pressed()
        self.mouse_rel = pygame.mouse.get_rel()
        self.mouse_pressed = pygame.mouse.get_pressed()

    def is_pressed(self, key: int) -> bool:
        return self.keys_pressed[key] if key < len(self.keys_pressed) else False

    def get_rotation_input(self) -> tuple[float, float]:
        """Returns (x, y) vector based on WASD keys or Mouse drag."""
        x, y = 0.0, 0.0
        # Keyboard
        if self.is_pressed(pygame.K_w): y -= 1.0
        if self.is_pressed(pygame.K_s): y += 1.0
        if self.is_pressed(pygame.K_a): x -= 1.0
        if self.is_pressed(pygame.K_d): x += 1.0
        
        # Mouse (Left Click Drag)
        if self.mouse_pressed[0]:
            x += self.mouse_rel[0] * 0.5
            y += self.mouse_rel[1] * 0.5
            
        return x, y
