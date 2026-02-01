import numpy as np
import moderngl
from pyrr import Matrix44
from typing import List

class CubeMesh:
    """
    Manages the 3D geometry and instanced rendering for 27 sub-cubes.
    """
    def __init__(self, ctx: moderngl.Context, program: moderngl.Program):
        self.ctx = ctx
        self.program = program
        
        # Cube size and spacing
        self.piece_size = 1.0
        self.spacing = 1.05
        
        # Standard Rubik's Colors (Normalized RGB)
        self.colors = {
            'U': (1.0, 1.0, 1.0), # White
            'D': (1.0, 1.0, 0.0), # Yellow
            'R': (1.0, 0.0, 0.0), # Red
            'L': (1.0, 0.5, 0.0), # Orange
            'F': (0.0, 0.0, 1.0), # Blue
            'B': (0.0, 1.0, 0.0), # Green
            'K': (0.1, 0.1, 0.1)  # Black (Internal/Gaps)
        }
        
        self._init_mesh()
        self._init_instances()

    def _init_mesh(self):
        # Vertex data: position (3f), normal (3f), face_index (1f)
        # We use face_index to assign different colors to different faces in the shader
        
        # Vertices for a unit cube with normals
        # 6 faces * 4 vertices per face = 24 vertices
        v = 0.5
        vertices = np.array([
            # Front (F) - Blue
            -v, -v,  v,  0, 0, 1,  4,
             v, -v,  v,  0, 0, 1,  4,
             v,  v,  v,  0, 0, 1,  4,
            -v,  v,  v,  0, 0, 1,  4,
            # Back (B) - Green
            -v, -v, -v,  0, 0,-1,  5,
            -v,  v, -v,  0, 0,-1,  5,
             v,  v, -v,  0, 0,-1,  5,
             v, -v, -v,  0, 0,-1,  5,
            # Top (U) - White
            -v,  v, -v,  0, 1, 0,  0,
            -v,  v,  v,  0, 1, 0,  0,
             v,  v,  v,  0, 1, 0,  0,
             v,  v, -v,  0, 1, 0,  0,
            # Bottom (D) - Yellow
            -v, -v, -v,  0,-1, 0,  1,
             v, -v, -v,  0,-1, 0,  1,
             v, -v,  v,  0,-1, 0,  1,
            -v, -v,  v,  0,-1, 0,  1,
            # Right (R) - Red
             v, -v, -v,  1, 0, 0,  2,
             v,  v, -v,  1, 0, 0,  2,
             v,  v,  v,  1, 0, 0,  2,
             v, -v,  v,  1, 0, 0,  2,
            # Left (L) - Orange
            -v, -v, -v, -1, 0, 0,  3,
            -v, -v,  v, -1, 0, 0,  3,
            -v,  v,  v, -1, 0, 0,  3,
            -v,  v, -v, -1, 0, 0,  3,
        ], dtype='f4')

        indices = np.array([
            0, 1, 2, 0, 2, 3,       # Front
            4, 5, 6, 4, 6, 7,       # Back
            8, 9, 10, 8, 10, 11,    # Top
            12, 13, 14, 12, 14, 15, # Bottom
            16, 17, 18, 16, 18, 19, # Right
            20, 21, 22, 20, 22, 23, # Left
        ], dtype='i4')

        self.vbo = self.ctx.buffer(vertices)
        self.ibo = self.ctx.buffer(indices)

    def _init_instances(self):
        # Initial positions for 27 sub-cubes (3x3x3)
        self.instance_matrices = np.zeros((27, 16), dtype='f4')
        self.instance_colors = np.zeros((27, 6, 3), dtype='f4') # 27 pieces, 6 faces, RGB
        
        # Standard Rubik's Colors (RGB)
        color_map = {
            0: (1.0, 1.0, 1.0), # White (U)
            1: (1.0, 1.0, 0.0), # Yellow (D)
            2: (1.0, 0.0, 0.0), # Red (R)
            3: (1.0, 0.5, 0.0), # Orange (L)
            4: (0.0, 0.0, 1.0), # Blue (F)
            5: (0.0, 1.0, 0.0), # Green (B)
            'K': (0.1, 0.1, 0.1) # Internal Black
        }
        
        idx = 0
        for x in [-1, 0, 1]:
            for y in [-1, 0, 1]:
                for z in [-1, 0, 1]:
                    # Matrix
                    mat = Matrix44.from_translation((x * self.spacing, y * self.spacing, z * self.spacing))
                    self.instance_matrices[idx] = mat.flatten()
                    
                    # Colors for 6 faces: F, B, U, D, R, L (matching _init_mesh order)
                    p_colors = [color_map['K']] * 6
                    if z == 1:  p_colors[0] = color_map[4] # Front
                    if z == -1: p_colors[1] = color_map[5] # Back
                    if y == 1:  p_colors[2] = color_map[0] # Top
                    if y == -1: p_colors[3] = color_map[1] # Bottom
                    if x == 1:  p_colors[4] = color_map[2] # Right
                    if x == -1: p_colors[5] = color_map[3] # Left
                    
                    self.instance_colors[idx] = np.array(p_colors)
                    idx += 1
        
        self.instance_vbo = self.ctx.buffer(self.instance_matrices)
        self.color_vbo = self.ctx.buffer(self.instance_colors)
        
        self.vao = self.ctx.vertex_array(
            self.program,
            [
                (self.vbo, '3f 3f 1f', 'in_position', 'in_normal', 'in_face_idx'),
                (self.instance_vbo, '16f /i', 'in_model_matrix'),
                (self.color_vbo, '3f 3f 3f 3f 3f 3f /i', 
                 'in_color_f', 'in_color_b', 'in_color_u', 'in_color_d', 'in_color_r', 'in_color_l')
            ],
            self.ibo
        )

    def get_face_indices(self, face: str) -> List[int]:
        """Returns the indices of the 9 sub-cubes currently at a specific face position."""
        indices = []
        for idx in range(27):
            # Extract translation from the 4x4 matrix (last column, first 3 elements)
            # Matrix is stored flattened in self.instance_matrices[idx]
            mat = self.instance_matrices[idx].reshape((4, 4))
            pos = mat[3, :3] # Pyrr uses row-major for translation in the 4th row
            
            # Use a small epsilon for float comparison
            eps = 0.1
            if face == 'U' and abs(pos[1] - self.spacing) < eps: indices.append(idx)
            elif face == 'D' and abs(pos[1] + self.spacing) < eps: indices.append(idx)
            elif face == 'L' and abs(pos[0] + self.spacing) < eps: indices.append(idx)
            elif face == 'R' and abs(pos[0] - self.spacing) < eps: indices.append(idx)
            elif face == 'F' and abs(pos[2] - self.spacing) < eps: indices.append(idx)
            elif face == 'B' and abs(pos[2] + self.spacing) < eps: indices.append(idx)
        return indices

    def get_matrices(self, indices: List[int]) -> List[np.ndarray]:
        return [self.instance_matrices[i] for i in indices]

    def set_matrices(self, indices: List[int], matrices: np.ndarray):
        for i, idx in enumerate(indices):
            self.instance_matrices[idx] = matrices[i]
        self.instance_vbo.write(self.instance_matrices)

    def render(self):
        self.vao.render(instances=27)
