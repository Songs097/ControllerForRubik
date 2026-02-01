# Tasks: Rubik's Cube Controller Core

**Input**: Design documents from `/specs/001-rubiks-cube-core/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and environment configuration

- [x] T001 Initialize Python virtual environment and install dependencies (moderngl, pygame, numpy, pytest)
- [x] T002 [P] Create project directory structure (core/, renderer/, input/, animation/, ui/, tests/)
- [ ] T003 Configure pytest and project-wide linting (black/flake8)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core logic and basic rendering context initialization

- [x] T004 Implement `core/cube_state.py` using a 6x9 matrix or 27-piece coordinate system for Singmaster rotation logic
- [x] T005 [P] Implement `rotate(face: str, clockwise: bool)` in `core/cube_state.py` supporting U/D/L/R/F/B and primes
- [x] T006 [P] Write pytest unit tests for `core/cube_state.py` validating rotations, `is_solved()`, and boundary cases (Target: 100% coverage)
- [ ] T007 Implement `core/history_manager.py` with Command pattern for undo/redo (100 step limit, state delta optimization)
- [x] T008 Initialize pygame window with OPENGL|DOUBLEBUF (Version 3.3 Core Profile) in `renderer/opengl_renderer.py`
- [x] T009 [P] Implement base GLSL shaders in `renderer/shaders/` and ModernGL VAO/VBO for a single cube (BoxGeometry)

**Checkpoint**: Core logic validated by tests; OpenGL window opens with a single rendered box.

---

## Phase 3: User Story 1 - 3D Visualization & Rendering (Priority: P1) 🎯 MVP

**Goal**: Full 3x3 cube rendering with lighting and shadows

- [ ] T010 [P] [US1] Create `renderer/cube_mesh.py` to generate 27 sub-cubes with 1.05 spacing and standard Rubik's colors
- [ ] T011 [US1] Implement color synchronization in `renderer/cube_mesh.py` to update pieces from `CubeState` via Instance Data
- [ ] T012 [P] [US1] Add Blinn-Phong lighting (directional + ambient) and simple shadow mapping in `renderer/shaders/`
- [ ] T013 [US1] Implement Orbiting Spherical Camera class supporting mouse drag and joystick input in `renderer/opengl_renderer.py`

**Checkpoint**: 3x3 Rubik's cube is visible and can be orbited; colors match the logic state.

---

## Phase 4: User Story 2 - Dual-Mode Control (Priority: P1)

**Goal**: Seamless hand-off between controller and keyboard

- [ ] T014 [P] [US2] Implement `input/gamepad_handler.py` for device connection (JOYDEVICEADDED) and axis/button polling
- [ ] T015 [P] [US2] Implement `input/keyboard_handler.py` using `pygame.key.get_pressed()` for WASD and direction keys
- [ ] T016 [US2] Implement `input/input_router.py` with priority logic (deadzone: 0.15) to prevent input conflicts

---

## Phase 5: User Story 3 - Interactive Rotations & Feedback (Priority: P1)

**Goal**: Smooth 300ms animations and move queueing

- [ ] T017 [US3] Implement `animation/animator.py` using `pygame.time.Clock` for 300ms matrix/quaternion interpolation
- [ ] T018 [P] [US3] Implement face selection logic based on camera angle with visual highlight (emissive/wireframe)
- [ ] T019 [US3] Integrate animator with `main.py` and input router, using `is_animating` lock for atomic rotations

**Checkpoint**: User can rotate layers with smooth animations using controller or keyboard.

---

## Phase 6: User Story 4, 5 & 6 - UI, Persistence & Advanced Features (Priority: P2/P3)

- [ ] T020 [US5] Implement 2D HUD overlay in `ui/hud.py` using `pygame.draw` (timer, moves, face indicator)
- [ ] T021 [US5] Implement 3D/2D mixed rendering pipeline in `main.py` (3D scene -> HUD -> flip)
- [ ] T022 [P] [US4] Implement JSON serialization for `CubeState` and auto-save (every 10s or per move)
- [ ] T023 [P] [US6] Implement "Scramble" function generating 20 random valid moves with auto-playback

---

## Phase N: Polish & Constitution Compliance

**Purpose**: Final verification against project rules

- [ ] T024 [P] Verify 100% test coverage for `core/cube_logic.py` (pytest)
- [ ] T025 [P] Performance profiling: Verify 60fps (ModernGL Instancing) and VSync
- [ ] T026 [P] Resource check: CPU < 50% (single core), RAM < 200MB
- [ ] T027 [P] Check file line limits (core_logic < 300, renderer < 400)
- [ ] T028 [P] Package application using PyInstaller for Win/Mac/Linux
- [ ] T029 Create `requirements.txt` and `README.md` with controller configuration guide

## Dependencies & Execution Order

- **Foundational (Phase 2)**: Must be complete before any visualization or input work.
- **US1 (Phase 3)**: Required for US3 interaction.
- **US2 (Phase 4)**: Can run in parallel with US1, but required for US3.
- **US3 (Phase 5)**: The primary gameplay loop, depends on US1 and US2.
- **US4/5/6 (Phase 6)**: Polish features, depend on US3.
- **Polish (Phase N)**: Final validation and packaging.

## Parallel Execution Examples

```bash
# Setup tasks:
Task: "T002 [P] Create project directory structure"
Task: "T003 Configure pytest and project-wide linting"

# Foundational logic:
Task: "T005 [P] Implement rotate() in core/cube_state.py"
Task: "T006 [P] Write pytest unit tests for core/cube_state.py"

# Rendering:
Task: "T010 [P] [US1] Create renderer/cube_mesh.py"
Task: "T012 [P] [US1] Add Blinn-Phong lighting"
```
