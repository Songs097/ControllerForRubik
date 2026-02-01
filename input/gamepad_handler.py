import pygame
from typing import Optional, Dict

class GamepadHandler:
    """
    Handles Xbox/PS controller input using pygame.joystick.
    """
    def __init__(self, deadzone: float = 0.15):
        self.deadzone = deadzone
        self.joystick: Optional[pygame.joystick.Joystick] = None
        self._init_joystick()

    def _init_joystick(self):
        if pygame.joystick.get_count() > 0:
            self.joystick = pygame.joystick.Joystick(0)
            self.joystick.init()
            print(f"Controller connected: {self.joystick.get_name()}")
        else:
            self.joystick = None

    def update(self):
        """Check for device changes."""
        count = pygame.joystick.get_count()
        if count > 0 and self.joystick is None:
            self._init_joystick()
        elif count == 0 and self.joystick is not None:
            print("Controller disconnected")
            self.joystick = None

    def get_axis_vector(self, left_stick: bool = True) -> tuple[float, float]:
        """Returns (x, y) vector for left or right stick with deadzone applied."""
        if not self.joystick:
            return 0.0, 0.0
        
        if left_stick:
            x = self.joystick.get_axis(0)
            y = self.joystick.get_axis(1)
        else:
            # Right stick on Xbox: Axis 2 (Horizontal), Axis 3 (Vertical)
            # Note: Some older drivers use Axis 3/4
            x = self.joystick.get_axis(2)
            y = self.joystick.get_axis(3)
            
        # Apply deadzone
        if abs(x) < self.deadzone: x = 0.0
        if abs(y) < self.deadzone: y = 0.0
        
        return x, y

    def get_button_down(self, button_idx: int) -> bool:
        """Checks if button is currently pressed with index safety."""
        if not self.joystick:
            return False
        try:
            if button_idx < self.joystick.get_numbuttons():
                return self.joystick.get_button(button_idx)
        except pygame.error:
            pass
        return False

    def get_triggers(self) -> float:
        """Returns LT/RT balance (-1.0 to 1.0) with axis safety."""
        if not self.joystick: return 0.0
        try:
            num_axes = self.joystick.get_numaxes()
            lt = 0.0
            rt = 0.0
            if num_axes > 4:
                lt = (self.joystick.get_axis(4) + 1.0) / 2.0
            if num_axes > 5:
                rt = (self.joystick.get_axis(5) + 1.0) / 2.0
            return rt - lt
        except pygame.error:
            return 0.0

    def get_hat(self) -> tuple[int, int]:
        """Returns (x, y) for the D-pad (hat)."""
        if not self.joystick or self.joystick.get_numhats() == 0:
            return 0, 0
        try:
            return self.joystick.get_hat(0)
        except pygame.error:
            return 0, 0
