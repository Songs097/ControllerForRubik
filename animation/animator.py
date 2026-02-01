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
        self.total_angle = 0.0
        self.axis = (0.0, 0.0, 0.0)
        self.on_finished: Optional[Callable] = None

    def start_animation(self, move: str, indices: List[int], current_matrices: List[np.ndarray], on_finished: Callable):
        if self.is_animating:
            return False
        
        self.current_move = move
        self.rotating_indices = indices
        self.start_matrices = [m.copy() for m in current_matrices]
        self.on_finished = on_finished
        
        # Calculate rotation parameters
        face = move[0]
        prime = "'" in move
        double = "2" in move
        
        # Determine axis (outward from face)
        self.axis = (0.0, 0.0, 0.0)
        if face == 'R': self.axis = (1.0, 0.0, 0.0)
        elif face == 'L': self.axis = (-1.0, 0.0, 0.0)
        elif face == 'U': self.axis = (0.0, 1.0, 0.0)
        elif face == 'D': self.axis = (0.0, -1.0, 0.0)
        elif face == 'F': self.axis = (0.0, 0.0, 1.0)
        elif face == 'B': self.axis = (0.0, 0.0, -1.0)
        
        # Total angle in degrees (Singmaster CW is -90 around outward axis)
        self.total_angle = -90.0 * (2 if double else (-1 if prime else 1))
        
        self.progress = 0.0
        self.is_animating = True
        return True

    def update(self, dt: float) -> Optional[np.ndarray]:
        if not self.is_animating:
            return None
            
        self.progress += dt / self.duration
        is_done = False
        if self.progress >= 1.0:
            self.progress = 1.0
            is_done = True
            
        # Calculate current rotation matrix for this frame's progress
        current_angle = self.total_angle * self.progress
        quat = Quaternion.from_axis_rotation(self.axis, np.radians(current_angle))
        rot_mat = Matrix44.from_quaternion(quat)
        
        current_matrices = []
        for start_m in self.start_matrices:
            # Physics logic: The layer rotates around the cube's center (origin)
            # We apply the rotation to the start position/orientation of each piece
            m44 = Matrix44(start_m.reshape((4, 4)))
            # ModelMatrix_new = Rotation_around_origin * ModelMatrix_start
            # This ensures both position and orientation are rotated around the center
            res = rot_mat @ m44
            current_matrices.append(np.array(res.flatten()))
            
        if is_done:
            self.is_animating = False
            if self.on_finished:
                self.on_finished()
                
        return np.array(current_matrices)
