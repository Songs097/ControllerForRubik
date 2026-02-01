import pytest
import numpy as np
from animation.animator import Animator

def test_animator_initialization():
    animator = Animator(duration=0.3)
    assert not animator.is_animating
    assert animator.progress == 0.0

def test_animator_start_and_update():
    animator = Animator(duration=0.1)
    
    # Mock data: 1 piece (flattened 4x4 identity)
    indices = [0]
    start_matrices = [np.eye(4, dtype='f4').flatten()]
    
    def on_finished():
        pass

    # Start U rotation
    success = animator.start_animation('U', indices, start_matrices, on_finished)
    assert success
    assert animator.is_animating
    
    # Update midway
    interp = animator.update(0.05)
    assert interp is not None
    assert interp.shape == (1, 16)
    assert animator.is_animating
    
    # Update to finish
    final = animator.update(0.06)
    assert final is not None
    assert final.shape == (1, 16)
    assert not animator.is_animating

def test_animator_matrix_math_no_crash():
    animator = Animator(duration=0.1)
    indices = [0]
    # Use a real-world flattened matrix
    start_matrices = [np.random.rand(16).astype('f4')]
    
    # This should not raise ValueError anymore
    animator.start_animation('R', indices, start_matrices, lambda: None)
    animator.update(0.05)
