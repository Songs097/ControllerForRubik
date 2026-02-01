import pygame

class HUD:
    """
    Renders 2D overlay information using pygame.
    """
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont('Arial', 24, bold=True)
        self.small_font = pygame.font.SysFont('Arial', 18)
        self.colors = {
            'U': (255, 255, 255),
            'D': (255, 255, 0),
            'R': (255, 0, 0),
            'L': (255, 165, 0),
            'F': (0, 0, 255),
            'B': (0, 255, 0),
            'TEXT': (200, 200, 200)
        }

    def render(self, selected_face: str, moves: int, timer: float, controller_connected: bool):
        # 1. Selected Face Indicator
        face_text = self.font.render(f"Face: {selected_face}", True, self.colors.get(selected_face, self.colors['TEXT']))
        self.screen.blit(face_text, (20, 20))
        
        # 2. Moves and Timer
        moves_text = self.small_font.render(f"Moves: {moves}", True, self.colors['TEXT'])
        timer_text = self.small_font.render(f"Time: {timer:.1f}s", True, self.colors['TEXT'])
        self.screen.blit(moves_text, (20, 50))
        self.screen.blit(timer_text, (20, 75))
        
        # 3. Controller Status
        status_color = (0, 255, 0) if controller_connected else (255, 0, 0)
        status_text = self.small_font.render("Gamepad: " + ("OK" if controller_connected else "MISSING"), True, status_color)
        self.screen.blit(status_text, (20, 110))
        
        # 4. Controls Guide
        guide_y = self.screen.get_height() - 100
        guide = [
            "LS: Orbit Camera | RS: Select Face | A/B: Rotate CW/CCW",
            "LB/RB: Cycle Face | LT/RT: Zoom | D-Pad: Undo/Redo",
            "WASD: Orbit | Space: Rotate | Shift: Reverse Direction"
        ]
        for i, line in enumerate(guide):
            g_text = self.small_font.render(line, True, (150, 150, 150))
            self.screen.blit(g_text, (20, guide_y + i * 25))
