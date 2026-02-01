import numpy as np
from pyrr import Matrix44, Quaternion
from typing import List, Optional, Callable

class Animator:
    """
    Handles smooth interpolation for layer rotations.
    """
    def __init__(self, duration: float = 0.3):
        self.duration = duration
        self.is_animating = False
        self.progress = 0.0
        self.current_move: Optional[str] = None
        self.rotating_indices: List[int] = []
        self.start_matrices: List[np.ndarray] = []
        self.target_matrices: List[np.ndarray] = []
        self.on_finished: Optional[Callable] = None

    def start_animation(self, move: str, indices: List[int], current_matrices: List[np.ndarray], on_finished: Callable):
        if self.is_animating:
            return False
        
        self.current_move = move
        self.rotating_indices = indices
        self.start_matrices = [m.copy() for m in current_matrices]
        self.on_finished = on_finished
        
        # Calculate target matrices
        # Parse Singmaster move
        face = move[0]
        prime = "'" in move
        double = "2" in move
        # Standard Singmaster Clockwise defined by looking at the face from outside
        # In our coordinate system:
        # R (Right, x=+1): CW around +X
        # L (Left,  x=-1): CW around -X
        # U (Top,   y=+1): CW around +Y
        # D (Bottom,y=-1): CW around -Y
        # F (Front, z=+1): CW around +Z
        # B (Back,  z=-1): CW around -Z
        
        axis = (0.0, 0.0, 0.0)
        
        if face == 'R': axis = (1.0, 0.0, 0.0)
        elif face == 'L': axis = (-1.0, 0.0, 0.0)
        elif face == 'U': axis = (0.0, 1.0, 0.0)
        elif face == 'D': axis = (0.0, -1.0, 0.0)
        elif face == 'F': axis = (0.0, 0.0, 1.0)
        elif face == 'B': axis = (0.0, 0.0, -1.0)
        
        # angle is -90 for CW in a right-handed system when looking along the positive axis
        # But we are using the axis directed OUTWARDS from the face.
        # So for each face, CW rotation around the outward-pointing axis is -90 degrees.
        angle = -90.0 * (2 if double else (-1 if prime else 1))
        
        # In pyrr, the method is Matrix44.from_quaternion or we can use axis rotation via Quaternion
        from pyrr import Quaternion
        quat = Quaternion.from_axis_rotation(axis, np.radians(angle))
        
        # Ensure rot_mat is a proper Matrix44 object
        rot_mat = Matrix44.from_quaternion(quat)
        
        self.target_matrices = []
        for m in self.start_matrices:
            # Pyrr matrices can be tricky with multiplication. 
            # Ensure we are multiplying Matrix44 @ Matrix44
            # We convert to plain numpy array to avoid pyrr's custom __sub__ broadcasting issues later
            m44 = Matrix44(m.reshape((4, 4)))
            target_m44 = rot_mat @ m44
            self.target_matrices.append(np.array(target_m44.flatten()))
        
        # Also ensure start_matrices are plain numpy arrays
        self.start_matrices = [np.array(m) for m in self.start_matrices]
        
        self.progress = 0.0
        self.is_animating = True
        return True

    def update(self, dt: float) -> Optional[np.ndarray]:
        if not self.is_animating:
            return None
            
        self.progress += dt / self.duration
        if self.progress >= 1.0:
            self.progress = 1.0
            self.is_animating = False
            if self.on_finished:
                self.on_finished()
            return np.array(self.target_matrices)
            
        current = []
        for start, target in zip(self.start_matrices, self.target_matrices):
            # Decompose matrices for better interpolation
            # Since it's a pure rotation around origin, we can lerp the matrices 
            # but to avoid scaling artifacts we should ideally use quaternions.
            # For 90 degree increments, a simple LERP of the matrix elements 
            # is often acceptable for 0.3s, but let's do a slightly better approach.
            
            interp = start + (target - start) * self.progress
            current.append(interp)
            
        return np.array(current)
