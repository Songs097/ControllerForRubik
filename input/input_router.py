from .gamepad_handler import GamepadHandler
from .keyboard_handler import KeyboardHandler
import pygame
from typing import Optional

class InputRouter:
    """
    Merges gamepad and keyboard inputs, prioritizing gamepad.
    """
    def __init__(self):
        self.gamepad = GamepadHandler()
        self.keyboard = KeyboardHandler()
        self.selected_face = 'U'
        self.faces = ['U', 'D', 'L', 'R', 'F', 'B']
        self._last_face_move = 0.0

    def update(self, dt: float):
        self.gamepad.update()
        self.keyboard.update()
        self._update_face_selection(dt)

    def _update_face_selection(self, dt: float):
        # Gamepad Right Stick for face selection
        rx, ry = self.gamepad.get_axis_vector(left_stick=False)
        self._last_face_move += dt
        
        if self._last_face_move > 0.2: # debounce selection
            if ry < -0.5: self.selected_face = 'U'; self._last_face_move = 0
            elif ry > 0.5: self.selected_face = 'D'; self._last_face_move = 0
            elif rx < -0.5: self.selected_face = 'L'; self._last_face_move = 0
            elif rx > 0.5: self.selected_face = 'R'; self._last_face_move = 0
            
            # RS Click for F/B toggle
            if self.gamepad.get_button_down(9): # Right Stick Click usually 9
                self.selected_face = 'B' if self.selected_face == 'F' else 'F'
                self._last_face_move = 0
                
            # RB/LB cycle
            if self.gamepad.get_button_down(5): # RB
                idx = (self.faces.index(self.selected_face) + 1) % 6
                self.selected_face = self.faces[idx]
                self._last_face_move = 0
            elif self.gamepad.get_button_down(4): # LB
                idx = (self.faces.index(self.selected_face) - 1) % 6
                self.selected_face = self.faces[idx]
                self._last_face_move = 0

    def get_camera_movement(self) -> tuple[float, float]:
        gx, gy = self.gamepad.get_axis_vector(left_stick=True)
        if gx != 0 or gy != 0:
            return gx, gy
        return self.keyboard.get_rotation_input()

    def get_zoom(self) -> float:
        return self.gamepad.get_triggers()

    def get_rotation_command(self) -> Optional[str]:
        # Xbox: A=0 (CW), B=1 (CCW)
        if self.gamepad.get_button_down(0): return self.selected_face
        if self.gamepad.get_button_down(1): return self.selected_face + "'"
        
        # Keyboard Space=CW, Shift+Space=CCW
        if self.keyboard.is_pressed(pygame.K_SPACE):
            if self.keyboard.is_pressed(pygame.K_LSHIFT) or self.keyboard.is_pressed(pygame.K_RSHIFT):
                return self.selected_face + "'"
            return self.selected_face
            
        return None
