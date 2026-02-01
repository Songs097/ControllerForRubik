import pygame
import moderngl
import numpy as np
from pyrr import Matrix44, Vector3
import sys
import random
from renderer.cube_mesh import CubeMesh
from input.input_router import InputRouter
from animation.animator import Animator
from ui.hud import HUD
from core.cube_state import CubeState

def get_inverse_move(move: str) -> str:
    if move.endswith("'"): return move[0]
    if move.endswith("2"): return move
    return move + "'"

def main():
    # Initialize Pygame
    pygame.init()
    pygame.joystick.init()
    
    win_size = (1280, 720)
    screen = pygame.display.set_mode(win_size, pygame.OPENGL | pygame.DOUBLEBUF | pygame.RESIZABLE)
    pygame.display.set_caption("Rubik's Cube Controller - 3x3 Pro")
    
    # Initialize ModernGL
    ctx = moderngl.create_context()
    ctx.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
    
    # Load Shaders
    with open('renderer/shaders/basic.vert', 'r') as f:
        vertex_shader = f.read()
    with open('renderer/shaders/basic.frag', 'r') as f:
        fragment_shader = f.read()
        
    prog = ctx.program(vertex_shader=vertex_shader, fragment_shader=fragment_shader)
    
    # Components
    cube_mesh = CubeMesh(ctx, prog)
    input_router = InputRouter()
    animator = Animator(duration=0.2) # Faster duration for better feel
    hud = HUD(screen)
    cube_logic = CubeState()
    
    # Uniforms Setup
    prog['light_pos'].value = (10.0, 10.0, 10.0)
    
    # State
    theta, phi, radius = 45.0, 45.0, 10.0
    move_count = 0
    start_time = pygame.time.get_ticks()
    
    # History & Queue
    move_history = []
    history_idx = -1
    command_queue = []
    
    clock = pygame.time.Clock()
    
    while True:
        delta_time = clock.tick(60) / 1000.0
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                ctx.release()
                pygame.quit()
                sys.exit()
            if event.type == pygame.VIDEORESIZE:
                win_size = (event.w, event.h)
                m_proj = Matrix44.perspective_projection(45.0, win_size[0] / win_size[1], 0.1, 100.0)
                prog['m_proj'].write(m_proj.astype('f4'))

        # Update Input
        input_router.update(delta_time)
        
        # Update Visual Selection (Flashing Effect)
        selected_indices = cube_mesh.get_face_indices(input_router.selected_face)
        cube_mesh.update_selection(selected_indices)
        
        # Camera
        cam_move = input_router.get_camera_movement()
        theta += cam_move[0] * 100.0 * delta_time
        phi -= cam_move[1] * 100.0 * delta_time # Negate Y for natural "Up is Up"
        # No clamp on phi to allow unlimited vertical rotation
        
        # Zoom
        radius += input_router.get_zoom() * 5.0 * delta_time
        radius = max(5.0, min(20.0, radius))
        
        # Handle Commands
        if not animator.is_animating:
            move = None
            is_undo_redo_scramble = False
            
            # 1. Check Command Queue
            if command_queue:
                move = command_queue.pop(0)
                is_undo_redo_scramble = True
            
            # 2. Check Input if queue empty
            if not move:
                move = input_router.get_rotation_command()
                if move:
                    # New manual move: clear redo stack
                    move_history = move_history[:history_idx+1]
                    move_history.append(move)
                    history_idx += 1
                
                # Undo/Redo/Scramble
                elif input_router.should_undo():
                    if history_idx >= 0:
                        move = get_inverse_move(move_history[history_idx])
                        history_idx -= 1
                        is_undo_redo_scramble = True
                
                elif input_router.should_redo():
                    if history_idx < len(move_history) - 1:
                        history_idx += 1
                        move = move_history[history_idx]
                        is_undo_redo_scramble = True
                
                elif input_router.should_scramble():
                    faces = ['U', 'D', 'L', 'R', 'F', 'B']
                    mods = ['', "'", '2']
                    last_face = ''
                    for _ in range(20):
                        f = random.choice([x for x in faces if x != last_face])
                        m = f + random.choice(mods)
                        command_queue.append(m)
                        # Add scramble moves to history so they can be undone
                        move_history.append(m)
                        history_idx += 1
                        last_face = f
            
            if move:
                indices = cube_mesh.get_face_indices(move[0])
                matrices = cube_mesh.get_matrices(indices)
                
                def on_finished():
                    nonlocal move_count, cube_logic
                    try:
                        move_count += 1
                        cube_logic = cube_logic.rotate(move)
                    except Exception as e:
                        print(f"Logic Error: {e}")
                
                try:
                    animator.start_animation(move, indices, matrices, on_finished)
                except Exception as e:
                    print(f"Animation Start Error: {e}")

        # Update Animation
        if animator.is_animating:
            interp_matrices = animator.update(delta_time)
            if interp_matrices is not None:
                cube_mesh.set_matrices(animator.rotating_indices, interp_matrices)

        # Rendering 3D
        ctx.clear(0.1, 0.1, 0.1)
        
        x = radius * np.cos(np.radians(phi)) * np.sin(np.radians(theta))
        y = radius * np.sin(np.radians(phi))
        z = radius * np.cos(np.radians(phi)) * np.cos(np.radians(theta))
        view_pos = (x, y, z)
        
        # Determine Up vector to allow crossing poles without flipping glitches
        up_y = 1.0 if np.cos(np.radians(phi)) >= 0 else -1.0
        m_view = Matrix44.look_at(view_pos, (0.0, 0.0, 0.0), (0.0, up_y, 0.0))
        m_proj = Matrix44.perspective_projection(45.0, win_size[0] / win_size[1], 0.1, 100.0)
        
        prog['m_proj'].write(m_proj.astype('f4'))
        prog['m_view'].write(m_view.astype('f4'))
        prog['view_pos'].value = view_pos
        
        cube_mesh.render()
        
        # Rendering 2D HUD
        hud.render(
            selected_face=input_router.selected_face,
            moves=move_count,
            timer=(pygame.time.get_ticks() - start_time) / 1000.0,
            controller_connected=input_router.gamepad.joystick is not None
        )
        
        pygame.display.flip()

if __name__ == "__main__":
    main()
