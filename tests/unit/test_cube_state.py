import pytest
import numpy as np
from core.cube_state import CubeState, COLORS

def test_initial_state_is_solved():
    cube = CubeState()
    assert cube.is_solved()

def test_rotate_r_then_r_prime():
    cube = CubeState()
    # R then R' should return to original state
    new_cube = cube.rotate('R').rotate("R'")
    assert new_cube.is_solved()
    for face in COLORS.keys():
        assert np.array_equal(new_cube.faces[face], cube.faces[face])

def test_rotate_r_color_changes():
    cube = CubeState()
    # Initial: F[:,2] is Blue (4), U[:,2] is White (0), B[:,0] is Green (5), D[:,2] is Yellow (1)
    # After R: F[:,2] becomes Yellow (1), U[:,2] becomes Blue (4), B[:,0] becomes White (0), D[:,2] becomes Green (5)
    new_cube = cube.rotate('R')
    
    assert np.all(new_cube.faces['F'][:, 2] == COLORS['D'])
    assert np.all(new_cube.faces['U'][:, 2] == COLORS['F'])
    assert np.all(new_cube.faces['B'][:, 0] == COLORS['U'])
    assert np.all(new_cube.faces['D'][:, 2] == COLORS['B'])
    assert not new_cube.is_solved()

def test_rotate_u():
    cube = CubeState()
    # U rotation: F[0,:] -> L[0,:] -> B[0,:] -> R[0,:] -> F[0,:]
    new_cube = cube.rotate('U')
    assert np.all(new_cube.faces['F'][0, :] == COLORS['R'])
    assert np.all(new_cube.faces['L'][0, :] == COLORS['F'])
    assert np.all(new_cube.faces['B'][0, :] == COLORS['L'])
    assert np.all(new_cube.faces['R'][0, :] == COLORS['B'])

def test_rotate_double_u():
    cube = CubeState()
    new_cube = cube.rotate('U2')
    # Twice U: F[0,:] becomes B[0,:] (Green), etc.
    assert np.all(new_cube.faces['F'][0, :] == COLORS['B'])
    assert np.all(new_cube.faces['B'][0, :] == COLORS['F'])
    assert np.all(new_cube.faces['L'][0, :] == COLORS['R'])
    assert np.all(new_cube.faces['R'][0, :] == COLORS['L'])

def test_complex_sequence():
    cube = CubeState()
    # "Sexy move": R U R' U'
    new_cube = cube.rotate('R').rotate('U').rotate("R'").rotate("U'")
    assert not new_cube.is_solved()
    
    # 6 times "Sexy move" returns cube to solved state
    for _ in range(5):
        new_cube = new_cube.rotate('R').rotate('U').rotate("R'").rotate("U'")
    assert new_cube.is_solved()

def test_immutability():
    cube = CubeState()
    original_faces = {face: arr.copy() for face, arr in cube.faces.items()}
    cube.rotate('R')
    for face in COLORS.keys():
        assert np.array_equal(cube.faces[face], original_faces[face])
