import numpy as np
from typing import Dict, List, Optional

# Standard Rubik's Cube Colors (ID representation)
# 0: White (U), 1: Yellow (D), 2: Red (R), 3: Orange (L), 4: Blue (F), 5: Green (B)
COLORS = {
    'U': 0, 'D': 1, 'R': 2, 'L': 3, 'F': 4, 'B': 5
}

class CubeState:
    """
    Represents the mathematical state of a 3x3 Rubik's Cube using a 6x9 color matrix.
    Each face is represented as a 3x3 numpy array.
    """
    def __init__(self, faces: Optional[Dict[str, np.ndarray]] = None):
        if faces is None:
            self.faces = {
                face: np.full((3, 3), color_id, dtype=int)
                for face, color_id in COLORS.items()
            }
        else:
            self.faces = faces

    def copy(self) -> 'CubeState':
        return CubeState({face: arr.copy() for face, arr in self.faces.items()})

    def rotate(self, move: str) -> 'CubeState':
        """
        Executes a rotation based on Singmaster notation (e.g., 'R', "R'", 'R2').
        Returns a NEW CubeState object (immutability).
        """
        new_state = self.copy()
        
        # Parse move
        face = move[0]
        prime = "'" in move
        double = "2" in move
        
        # Normalize face name to uppercase
        face = face.upper()
        
        # Apply rotation logic
        if face == 'U':
            self._rotate_face(new_state, 'U', prime, double)
            self._rotate_u_layer(new_state, prime, double)
        elif face == 'D':
            self._rotate_face(new_state, 'D', prime, double)
            self._rotate_d_layer(new_state, prime, double)
        elif face == 'L':
            self._rotate_face(new_state, 'L', prime, double)
            self._rotate_l_layer(new_state, prime, double)
        elif face == 'R':
            self._rotate_face(new_state, 'R', prime, double)
            self._rotate_r_layer(new_state, prime, double)
        elif face == 'F':
            self._rotate_face(new_state, 'F', prime, double)
            self._rotate_f_layer(new_state, prime, double)
        elif face == 'B':
            self._rotate_face(new_state, 'B', prime, double)
            self._rotate_b_layer(new_state, prime, double)
        
        return new_state

    def _rotate_face(self, state: 'CubeState', face: str, prime: bool, double: bool):
        """Rotates the 3x3 matrix of the face itself."""
        if double:
            state.faces[face] = np.rot90(state.faces[face], k=2)
        elif prime:
            state.faces[face] = np.rot90(state.faces[face], k=-1)
        else:
            state.faces[face] = np.rot90(state.faces[face], k=1)

    def _rotate_u_layer(self, state: 'CubeState', prime: bool, double: bool):
        # U face: F[0,:] -> L[0,:] -> B[0,:] -> R[0,:] -> F[0,:]
        times = 2 if double else (3 if prime else 1)
        for _ in range(times):
            temp = state.faces['F'][0, :].copy()
            state.faces['F'][0, :] = state.faces['R'][0, :]
            state.faces['R'][0, :] = state.faces['B'][0, :]
            state.faces['B'][0, :] = state.faces['L'][0, :]
            state.faces['L'][0, :] = temp

    def _rotate_d_layer(self, state: 'CubeState', prime: bool, double: bool):
        # D face: F[2,:] -> R[2,:] -> B[2,:] -> L[2,:] -> F[2,:]
        times = 2 if double else (3 if prime else 1)
        for _ in range(times):
            temp = state.faces['F'][2, :].copy()
            state.faces['F'][2, :] = state.faces['L'][2, :]
            state.faces['L'][2, :] = state.faces['B'][2, :]
            state.faces['B'][2, :] = state.faces['R'][2, :]
            state.faces['R'][2, :] = temp

    def _rotate_l_layer(self, state: 'CubeState', prime: bool, double: bool):
        # L face: F[:,0] -> D[:,0] -> B[:,2] -> U[:,0] -> F[:,0]
        # B is opposite, so its column index and order are flipped
        times = 2 if double else (3 if prime else 1)
        for _ in range(times):
            temp_f = state.faces['F'][:, 0].copy()
            temp_d = state.faces['D'][:, 0].copy()
            temp_b = state.faces['B'][:, 2].copy()
            temp_u = state.faces['U'][:, 0].copy()
            
            state.faces['F'][:, 0] = temp_u
            state.faces['D'][:, 0] = temp_f
            state.faces['B'][:, 2] = temp_d[::-1]
            state.faces['U'][:, 0] = temp_b[::-1]

    def _rotate_r_layer(self, state: 'CubeState', prime: bool, double: bool):
        # R face: F[:,2] -> U[:,2] -> B[:,0] -> D[:,2] -> F[:,2]
        times = 2 if double else (3 if prime else 1)
        for _ in range(times):
            temp_f = state.faces['F'][:, 2].copy()
            temp_u = state.faces['U'][:, 2].copy()
            temp_b = state.faces['B'][:, 0].copy()
            temp_d = state.faces['D'][:, 2].copy()
            
            state.faces['F'][:, 2] = temp_d
            state.faces['U'][:, 2] = temp_f
            state.faces['B'][:, 0] = temp_u[::-1]
            state.faces['D'][:, 2] = temp_b[::-1]

    def _rotate_f_layer(self, state: 'CubeState', prime: bool, double: bool):
        # F face: U[2,:] -> R[:,0] -> D[0,:] -> L[:,2] -> U[2,:]
        times = 2 if double else (3 if prime else 1)
        for _ in range(times):
            temp_u = state.faces['U'][2, :].copy()
            temp_r = state.faces['R'][:, 0].copy()
            temp_d = state.faces['D'][0, :].copy()
            temp_l = state.faces['L'][:, 2].copy()
            
            state.faces['U'][2, :] = temp_l[::-1]
            state.faces['R'][:, 0] = temp_u
            state.faces['D'][0, :] = temp_r[::-1]
            state.faces['L'][:, 2] = temp_d

    def _rotate_b_layer(self, state: 'CubeState', prime: bool, double: bool):
        # B face: U[0,:] -> L[:,0] -> D[2,:] -> R[:,2] -> U[0,:]
        times = 2 if double else (3 if prime else 1)
        for _ in range(times):
            temp_u = state.faces['U'][0, :].copy()
            temp_l = state.faces['L'][:, 0].copy()
            temp_d = state.faces['D'][2, :].copy()
            temp_r = state.faces['R'][:, 2].copy()
            
            state.faces['U'][0, :] = temp_r
            state.faces['L'][:, 0] = temp_u[::-1]
            state.faces['D'][2, :] = temp_l
            state.faces['R'][:, 2] = temp_d[::-1]

    def is_solved(self) -> bool:
        """Returns True if all faces have a uniform color."""
        for face in self.faces.values():
            if not np.all(face == face[0, 0]):
                return False
        return True

    def get_color_matrix(self) -> Dict[str, List[List[int]]]:
        """Returns the cube state as a dictionary of lists (for JSON)."""
        return {face: arr.tolist() for face, arr in self.faces.items()}
