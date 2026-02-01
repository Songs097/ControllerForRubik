import pygame
import moderngl
import numpy as np
from pyrr import Matrix44
import sys

def get_cube_data():
    # Vertices for a unit cube
    # (x, y, z, r, g, b)
    vertices = np.array([
        -0.5, -0.5,  0.5,  1, 0, 0,
         0.5, -0.5,  0.5,  0, 1, 0,
         0.5,  0.5,  0.5,  0, 0, 1,
        -0.5,  0.5,  0.5,  1, 1, 0,
        -0.5, -0.5, -0.5,  1, 0, 1,
         0.5, -0.5, -0.5,  0, 1, 1,
         0.5,  0.5, -0.5,  1, 1, 1,
        -0.5,  0.5, -0.5,  0, 0, 0,
    ], dtype='f4')

    indices = np.array([
        0, 1, 2, 2, 3, 0, # Front
        1, 5, 6, 6, 2, 1, # Right
        5, 4, 7, 7, 6, 5, # Back
        4, 0, 3, 3, 7, 4, # Left
        3, 2, 6, 6, 7, 3, # Top
        4, 5, 1, 1, 0, 4, # Bottom
    ], dtype='i4')
    
    return vertices, indices

def main():
    # Initialize Pygame
    pygame.init()
    pygame.display.set_mode((1280, 720), pygame.OPENGL | pygame.DOUBLEBUF | pygame.RESIZABLE)
    pygame.display.set_caption("Rubik's Cube Controller - Init Test")
    
    # Initialize ModernGL
    ctx = moderngl.create_context()
    ctx.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
    
    # Load Shaders
    with open('renderer/shaders/basic.vert', 'r') as f:
        vertex_shader = f.read()
    with open('renderer/shaders/basic.frag', 'r') as f:
        fragment_shader = f.read()
        
    prog = ctx.program(vertex_shader=vertex_shader, fragment_shader=fragment_shader)
    
    # Buffers
    vertices, indices = get_cube_data()
    vbo = ctx.buffer(vertices)
    ibo = ctx.buffer(indices)
    
    # VAO
    vao = ctx.vertex_array(prog, [
        (vbo, '3f 3f', 'in_position', 'in_color')
    ], ibo)
    
    # Uniforms
    m_proj = Matrix44.perspective_projection(45.0, 1280 / 720, 0.1, 100.0)
    m_view = Matrix44.look_at(
        (3.0, 3.0, 3.0), # Camera position
        (0.0, 0.0, 0.0), # Look at
        (0.0, 1.0, 0.0)  # Up vector
    )
    
    prog['m_proj'].write(m_proj.astype('f4'))
    prog['m_view'].write(m_view.astype('f4'))
    
    clock = pygame.time.Clock()
    angle = 0.0
    
    while True:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                ctx.release()
                pygame.quit()
                sys.exit()
            if event.type == pygame.VIDEORESIZE:
                m_proj = Matrix44.perspective_projection(45.0, event.w / event.h, 0.1, 100.0)
                prog['m_proj'].write(m_proj.astype('f4'))

        # Update
        angle += 1.0
        m_model = Matrix44.from_y_rotation(np.radians(angle))
        prog['m_model'].write(m_model.astype('f4'))
        
        # Render
        ctx.clear(0.1, 0.1, 0.1)
        vao.render()
        
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()
