import numpy as np
import moderngl
from pyrr import Matrix44
from typing import List

def normalize(v):
    norm = np.linalg.norm(v)
    if norm == 0: return v
    return v / norm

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
        # We'll create a beveled cube mesh.
        # This mesh has beveled edges and corners for a smoother look.
        # r is the radius of the bevel.
        size = 0.5
        r = 0.08 
        s = size - r
        
        # Vertex data: position (3f), normal (3f), face_index (1f)
        vertices = []
        
        # Helper to add a quad
        def add_quad(p1, p2, p3, p4, normal, face_idx):
            vertices.extend([*p1, *normal, face_idx])
            vertices.extend([*p2, *normal, face_idx])
            vertices.extend([*p3, *normal, face_idx])
            vertices.extend([*p1, *normal, face_idx])
            vertices.extend([*p3, *normal, face_idx])
            vertices.extend([*p4, *normal, face_idx])

        # 6 Main Faces (Stickers)
        # Front (F) - Blue
        add_quad([-s, -s, size], [s, -s, size], [s, s, size], [-s, s, size], [0, 0, 1], 4)
        # Back (B) - Green
        add_quad([-s, -s, -size], [-s, s, -size], [s, s, -size], [s, -s, -size], [0, 0, -1], 5)
        # Top (U) - White
        add_quad([-s, size, -s], [-s, size, s], [s, size, s], [s, size, -s], [0, 1, 0], 0)
        # Bottom (D) - Yellow
        add_quad([-s, -size, -s], [s, -size, -s], [s, -size, s], [-s, -size, s], [0, -1, 0], 1)
        # Right (R) - Red
        add_quad([size, -s, -s], [size, s, -s], [size, s, s], [size, -s, s], [1, 0, 0], 2)
        # Left (L) - Orange
        add_quad([-size, -s, -s], [-size, -s, s], [-size, s, s], [-size, s, -s], [-1, 0, 0], 3)

        # 12 Beveled Edges (Black/Internal)
        # These don't have stickers, they are part of the piece body
        # For simplicity, we assign face_idx = -1 (Internal Black)
        # We need to add them to the mesh so they are visible.
        k = -1 # Internal/Bevel index (we'll handle this in shader or color map)
        
        # Front-Top
        add_quad([-s, s, size], [s, s, size], [s, size, s], [-s, size, s], normalize([0, 1, 1]), k)
        # Front-Bottom
        add_quad([-s, -size, s], [s, -size, s], [s, -s, size], [-s, -s, size], normalize([0, -1, 1]), k)
        # Front-Left
        add_quad([-size, -s, s], [-s, -s, size], [-s, s, size], [-size, s, s], normalize([-1, 0, 1]), k)
        # Front-Right
        add_quad([s, -s, size], [size, -s, s], [size, s, s], [s, s, size], normalize([1, 0, 1]), k)
        
        # Back-Top
        add_quad([-s, size, -size], [s, size, -size], [s, s, -size], [-s, s, -size], normalize([0, 1, -1]), k)
        # Back-Bottom
        add_quad([-s, -s, -size], [s, -s, -size], [s, -size, -size], [-s, -size, -size], normalize([0, -1, -1]), k)
        # Back-Left
        add_quad([-size, s, -s], [-s, s, -size], [-s, -s, -size], [-size, -s, -s], normalize([-1, 0, -1]), k)
        # Back-Right
        add_quad([s, s, -size], [size, s, -s], [size, -s, -s], [s, -s, -size], normalize([1, 0, -1]), k)
        
        # Top-Left
        add_quad([-size, size, -s], [-size, size, s], [-s, size, s], [-s, size, -s], normalize([-1, 1, 0]), k)
        # Top-Right
        add_quad([s, size, -s], [s, size, s], [size, size, s], [size, size, -s], normalize([1, 1, 0]), k)
        # Bottom-Left
        add_quad([-size, -size, -s], [-s, -size, -s], [-s, -size, s], [-size, -size, s], normalize([-1, -1, 0]), k)
        # Bottom-Right
        add_quad([s, -size, -s], [size, -size, -s], [size, -size, s], [s, -size, s], normalize([1, -1, 0]), k)

        # 8 Beveled Corners (Triangle quads for simplicity)
        # F-U-L
        add_quad([-s, s, size], [-s, size, s], [-size, size, s], [-size, s, s], normalize([-1, 1, 1]), k) # Corner is actually a small face
        # F-U-R
        add_quad([s, size, s], [s, s, size], [size, s, s], [size, size, s], normalize([1, 1, 1]), k)
        # F-D-L
        add_quad([-size, -size, s], [-s, -size, s], [-s, -s, size], [-size, -s, s], normalize([-1, -1, 1]), k)
        # F-D-R
        add_quad([s, -size, s], [size, -size, s], [size, -s, s], [s, -s, size], normalize([1, -1, 1]), k)
        
        # B-U-L
        add_quad([-size, size, -s], [-s, size, -s], [-s, s, -size], [-size, s, -s], normalize([-1, 1, -1]), k)
        # B-U-R
        add_quad([s, size, -s], [size, size, -s], [size, s, -s], [s, s, -size], normalize([1, 1, -1]), k)
        # B-D-L
        add_quad([-size, -s, -s], [-s, -s, -size], [-s, -size, -size], [-size, -size, -s], normalize([-1, -1, -1]), k)
        # B-D-R
        add_quad([s, -s, -size], [size, -s, -s], [size, -size, -s], [s, -size, -size], normalize([1, -1, -1]), k)

        vertices = np.array(vertices, dtype='f4')
        self.vbo = self.ctx.buffer(vertices)
        
        # Since we use direct triangles in add_quad, we don't need an IBO or we can use a simple range
        # But to keep it consistent with the VAO, let's just use the vertices directly
        self.num_vertices = len(vertices) // 7 # 3 pos + 3 norm + 1 idx

    def _init_instances(self):
        # Initial positions for 27 sub-cubes (3x3x3)
        self.instance_matrices = np.zeros((27, 16), dtype='f4')
        self.instance_colors = np.zeros((27, 6, 3), dtype='f4') # 27 pieces, 6 faces, RGB
        self.instance_selection = np.zeros(27, dtype='f4') # 0 = normal, 1 = selected
        
        # Premium Rubik's Colors (Softer, less saturated)
        color_map = {
            0: (0.95, 0.95, 0.95), # White (U) - Off-white
            1: (0.90, 0.85, 0.10), # Yellow (D) - Golden yellow
            2: (0.80, 0.10, 0.10), # Red (R) - Deep red
            3: (0.90, 0.45, 0.05), # Orange (L) - Warm orange
            4: (0.10, 0.35, 0.80), # Blue (F) - Royal blue
            5: (0.15, 0.65, 0.15), # Green (B) - Forest green
            'K': (0.05, 0.05, 0.05) # Internal Black - Near black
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
        self.selection_vbo = self.ctx.buffer(self.instance_selection)
        
        self.vao = self.ctx.vertex_array(
            self.program,
            [
                (self.vbo, '3f 3f 1f', 'in_position', 'in_normal', 'in_face_idx'),
                (self.instance_vbo, '16f /i', 'in_model_matrix'),
                (self.color_vbo, '3f 3f 3f 3f 3f 3f /i', 
                 'in_color_f', 'in_color_b', 'in_color_u', 'in_color_d', 'in_color_r', 'in_color_l'),
                (self.selection_vbo, '1f /i', 'in_is_selected')
            ]
        )

    def update_selection(self, selected_indices: List[int]):
        """Updates which pieces should flash based on current selection."""
        self.instance_selection.fill(0.0)
        for idx in selected_indices:
            if 0 <= idx < 27:
                self.instance_selection[idx] = 1.0
        self.selection_vbo.write(self.instance_selection)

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
        self.vao.render(vertices=self.num_vertices, instances=27)
