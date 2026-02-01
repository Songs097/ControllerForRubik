# Data Model: Rubik's Cube Core

## Entities

### CubeState (Logic Layer)
Represents the mathematical state of the Rubik's cube.

| Field | Type | Description |
|-------|------|-------------|
| faces | Dict[str, np.ndarray] | 6 faces (U,D,L,R,F,B), each a 3x3 array of color IDs |
| history | List[str] | List of moves performed (e.g., ["R", "U'", "L2"]) |
| is_solved | bool | Calculated property based on faces consistency |

### RenderNode (Rendering Layer)
Represents a single sub-cube (piece) in 3D space.

| Field | Type | Description |
|-------|------|-------------|
| position | Vector3 (float) | Current (x, y, z) in local space |
| rotation | Quaternion/Matrix3x3 | Current orientation |
| base_colors | List[Color] | Initial colors of each face (6 total) |
| model_matrix | Matrix4x4 | Calculated MVP component for Instanced Rendering |

### AnimationState
Tracks active rotation animations.

| Field | Type | Description |
|-------|------|-------------|
| active_layer | str | Name of the layer being rotated (e.g., "R", "Middle_X") |
| progress | float | 0.0 to 1.0 interpolation value |
| start_time | float | Timestamp when animation started |
| queue | Deque[str] | Pending moves to be executed |

## State Transitions

1. **IDLE**: Waiting for input.
2. **ROTATING**: Animation playing (300ms). Input is queued but state update is deferred.
3. **UPDATING**: Animation finished. `CubeState` matrix is updated, piece positions are snapped to grid.
4. **CELEBRATING**: `is_solved` detected. Trigger particle effects.
