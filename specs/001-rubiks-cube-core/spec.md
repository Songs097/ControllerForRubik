# Feature Specification: Rubik's Cube Controller Core

**Feature Branch**: `001-rubiks-cube-core`  
**Created**: 2026-02-01  
**Status**: Draft  
**Input**: User description: "1. 核心功能：使用 PyOpenGL/ModernGL 渲染标准 3x3 魔方，27 个小立方体使用标准六色配色（白黄、红橙、蓝绿），支持光照和阴影 2. 窗口系统：使用 pygame 创建窗口（OpenGL 上下文），分辨率 1280x720，支持窗口大小调整，标题栏显示实时 FPS 3. 手柄交互映射：左摇杆控制相机轨道旋转（围绕魔方中心），右摇杆选择操作面/层，A键（Xbox）或×键（PS）执行 90° 旋转，B键切换顺逆时针，RB/LB 快速切换 U/D/L/R/F/B 六个面，Start键暂停 4. 键盘交互映射：WASD 控制相机旋转，方向键选择层，空格确认旋转，Shift 切换方向，Ctrl+Z/Y 撤销重做，R 键重置，ESC 退出 5. 视觉反馈：当前选中面高亮（发光效果或线框），旋转过程 300ms 平滑动画（使用插值或 tweener），操作完成后检测是否还原并显示庆祝粒子特效 6. 状态持久化：支持将当前魔方状态（颜色矩阵）导出为 JSON 文件（save/load），自动保存到本地文件防止程序崩溃丢失 7. UI界面：使用 pygame 绘制 2D HUD 覆盖层，显示当前选中的面（U/D/L/R/F/B）、旋转方向指示器、计时器、步数计数器、手柄连接状态指示 8. 辅助功能：操作历史记录（支持逐步回退），"Scramble" 一键打乱功能（生成合法随机序列），新手模式（显示操作建议箭头）"

## Clarifications

### Session 2026-02-01
- **Q: OpenGL 封装选择？** → **A: ModernGL**。ModernGL 提供更 Pythonic 的接口和更好的性能，符合宪法 60fps 的要求。
- **Q: 手柄库选择？** → **A: pygame.joystick**。与现有窗口系统 pygame 深度集成，减少依赖。
- **Q: 3D 模型细节？** → **A: Rounded Box**。增加圆角效果以提升视觉真实感，避免生硬的几何边缘。
- **Q: 并发操作策略？** → **A: 动作队列 (Queueing)**。允许用户快速输入，动作按顺序在动画完成后依次执行。
- **Q: 相机约束？** → **A: 球坐标轨道相机 (Orbit) + 缩放 (Zoom)**。固定围绕中心点，支持滚轮缩放，不支持平移。
- **Q: 打包分发？** → **A: 使用 PyInstaller**。生成独立可执行文件，方便跨平台分发。
- **Q: 数学库选择？** → **A: numpy**。利用 numpy 矩阵运算优势处理魔方旋转逻辑。

## User Scenarios & Testing *(mandatory)*

### User Story 1 - 3D Visualization & Rendering (Priority: P1)

As a user, I want to see a high-quality 3D Rubik's cube with realistic lighting and shadows so that the visual experience is polished and immersive.

**Why this priority**: Core visual identity of the application. Without rendering, the application has no purpose.

**Independent Test**: Launch the application; a 3x3 cube with standard colors (White/Yellow, Red/Orange, Blue/Green) should be visible in a 1280x720 window with proper shading.

**Acceptance Scenarios**:

1. **Given** the application is launched, **When** looking at the cube, **Then** all 27 sub-cubes should be rendered with their respective colors and respond to virtual lighting.
2. **Given** the window is open, **When** the window is resized, **Then** the OpenGL viewport should adjust accordingly without stretching the cube.

---

### User Story 2 - Dual-Mode Control (Controller/Keyboard) (Priority: P1)

As a player, I want to control the cube using either a gamepad or keyboard so that I can use my preferred input method with seamless transition.

**Why this priority**: Core interaction requirement. Ensures accessibility and flexibility for different setups.

**Independent Test**: Connect a controller and rotate the camera/layers; disconnect it and immediately use WASD/Space to perform the same actions.

**Acceptance Scenarios**:

1. **Given** a controller is connected, **When** the left stick is moved, **Then** the camera should orbit around the cube center.
2. **Given** the controller is disconnected, **When** WASD keys are pressed, **Then** the camera should orbit identically.

---

### User Story 3 - Interactive Rotations & Feedback (Priority: P1)

As a player, I want to rotate layers with smooth 300ms animations and see which face I am selecting so that I can play accurately and enjoy the motion.

**Why this priority**: Fundamental gameplay mechanic. Smoothness is critical for the "performance" goal in the constitution.

**Independent Test**: Select a face and press the rotate button; observe a 300ms smooth transition and a highlight effect on the active face.

**Acceptance Scenarios**:

1. **Given** a face is selected, **When** the rotation command is issued, **Then** the layer should rotate 90 degrees over exactly 300ms.
2. **Given** a rotation is completed, **When** the cube is in a solved state, **Then** a celebration particle effect should trigger.

---

### User Story 4 - State Management & Persistence (Priority: P2)

As a user, I want to save my cube state to a JSON file and have it auto-saved so that I never lose my progress.

**Why this priority**: Essential for long-term engagement and crash recovery.

**Independent Test**: Perform several rotations, close the app, and reopen; the cube should be in the exact same state as when it was closed.

**Acceptance Scenarios**:

1. **Given** a scrambled cube, **When** the save command is triggered, **Then** a JSON file containing the color matrix should be created.
2. **Given** the app crashes or closes, **When** restarted, **Then** the last known state should be automatically loaded.

---

### User Story 5 - UI & HUD Overlay (Priority: P2)

As a player, I want to see a 2D HUD showing my moves, time, and current selection so that I can track my performance.

**Why this priority**: Provides necessary metadata for the user to improve their speedcubing skills.

**Independent Test**: Play the game and verify that the move counter increments and the timer runs correctly on the HUD.

**Acceptance Scenarios**:

1. **Given** the game is active, **When** a rotation is performed, **Then** the step counter on the HUD should increase by 1.
2. **Given** the game is active, **When** the controller status changes, **Then** the HUD indicator should reflect the connection state.

---

### User Story 6 - Advanced Features (Scramble/History) (Priority: P3)

As a speedcuber, I want to scramble the cube with one click and undo/redo my moves so that I can practice specific patterns.

**Why this priority**: Enhances usability for experienced users but is not required for the basic "controller" experience.

**Independent Test**: Press the Scramble button to get a random state; press Ctrl+Z to undo the last move.

**Acceptance Scenarios**:

1. **Given** a solved cube, **When** the Scramble button is pressed, **Then** a sequence of valid random moves should be applied.
2. **Given** several moves have been made, **When** Undo is triggered, **Then** the cube state should revert to the previous step.

---

### Edge Cases

- **Controller Disconnect during Rotation**: If the controller is disconnected while a rotation animation is playing, the animation should finish, and input should fall back to keyboard.
- **Window Resizing to Extreme Ratios**: The cube should remain centered and not distorted even if the window is resized to a very narrow or very wide aspect ratio.
- **Save File Corruption**: If the auto-save JSON is corrupted, the system should default to a solved cube state rather than crashing.
- **Rapid Input Overlap**: If multiple rotation commands are sent before the 300ms animation finishes, they should be queued or ignored to prevent state corruption.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST implement core Rubik's cube logic using **numpy** for state matrix operations.
- **FR-002**: System MUST render the cube using **ModernGL** with rounded box (fillet) geometry.
- **FR-003**: System MUST support Controller input via **pygame.joystick** (Xbox/PS compatible).
- **FR-004**: System MUST support Keyboard fallback for all controls (WASD/Space/Shift/Ctrl).
- **FR-005**: System MUST handle seamless switching between controller and keyboard.
- **FR-006**: System MUST provide a 2D HUD overlay using pygame for move counts, timer, and selection status.
- **FR-007**: System MUST support JSON-based state persistence and auto-save.
- **FR-008**: System MUST implement 300ms smooth rotation animations with a **move queueing system** for rapid inputs.
- **FR-009**: System MUST implement an **Orbiting Spherical Camera** with scroll-based zoom.

### Non-Functional Requirements (Constitution Compliance)

- **NFR-001**: Performance MUST maintain 60fps with VSync enabled (ModernGL optimized).
- **NFR-002**: Resource Usage: CPU < 50% (single core), RAM < 200MB.
- **NFR-003**: Code Quality: 100% pytest coverage for `core/cube_logic.py`.
- **NFR-004**: Architecture: Strict decoupling between logic and rendering layers.
- **NFR-005**: File Limits: `core/cube_logic.py` < 300 lines, `renderer/opengl_renderer.py` < 400 lines.
- **NFR-006**: Platform: Support Windows, macOS, Linux via **PyInstaller standalone executables**.

### Key Entities *(include if feature involves data)*

- **CubeState**: A data structure (likely a 3D matrix or flattened array) representing the colors of all 54 stickers.
- **MoveHistory**: A stack-based record of all performed rotations to support Undo/Redo.
- **RotationAnimation**: A state object tracking the progress (0.0 to 1.0) of a current layer rotation.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Application maintains a stable 60 FPS on standard desktop hardware (tested via HUD/Title bar).
- **SC-002**: CPU usage remains under 50% on a single core during continuous rotation and camera orbiting.
- **SC-003**: Memory footprint does not exceed 200MB even after 1 hour of continuous operation.
- **SC-004**: 100% of core logic methods in `core/cube_logic.py` are covered by automated unit tests.
- **SC-005**: Rotation animations take exactly 300ms (within ±10ms variance).
- **SC-006**: JSON save files are under 10KB and can be shared across different platforms (Win/Mac/Linux).
