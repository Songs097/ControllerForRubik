# Implementation Plan: Rubik's Cube Controller Core

**Branch**: `001-rubiks-cube-core` | **Date**: 2026-02-01 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-rubiks-cube-core/spec.md`

## Summary

实现一个基于 Python 和 ModernGL 的 3x3 魔方模拟器。核心架构采用逻辑与渲染完全解耦的设计，支持手柄与键盘双模输入，并提供平滑的 300ms 旋转动画。技术方案采用 ModernGL 进行高性能 3D 渲染，numpy 处理数学逻辑，pygame 负责窗口管理和 UI 覆盖层。

## Technical Context

**Language/Version**: Python 3.x  
**Primary Dependencies**: ModernGL, pygame, numpy, PyInstaller  
**Storage**: JSON (Local file auto-save)  
**Testing**: pytest (100% coverage for `core/cube_logic.py` required)  
**Target Platform**: Windows, macOS, Linux (Wheels only)
**Project Type**: Python / OpenGL Desktop Application
**Performance Goals**: 60 FPS (VSync ON)
**Constraints**: <50% CPU (Single Core), <200MB RAM, No Unity/Unreal
**Scale/Scope**: Modular architecture, core/cube_logic.py < 300 lines, renderer/opengl_renderer.py < 400 lines

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **No Game Engines**: 使用 ModernGL/pygame，无 Unity/Unreal。
- [x] **Architecture Layering**: 核心逻辑 `core/` 与渲染 `renderer/` 完全解耦。
- [x] **Input Support**: 支持 `pygame.joystick` 和键盘无缝切换。
- [x] **Performance**: 采用 ModernGL 优化渲染，目标 60fps。
- [x] **Code Quality**: 强制类型注解和 100% pytest 覆盖。
- [x] **Modularity**: 严格遵守单文件行数限制（300/400行）。
- [x] **Cross-Platform**: 使用 wheels 依赖，支持 PyInstaller 打包。

## Project Structure

### Documentation (this feature)

```text
specs/001-rubiks-cube-core/
├── plan.md              # This file
├── research.md          # Phase 0: Algorithm & Rendering Research
├── data-model.md        # Phase 1: Cube State & Animation Models
├── quickstart.md        # Phase 1: Dev environment setup
├── contracts/           # Phase 1: Internal module interfaces
└── tasks.md             # Phase 2: Implementation tasks
```

### Source Code (repository root)

```text
core/
├── cube_state.py        # 6x9 matrix logic, Singmaster notation
└── history_manager.py   # Command pattern, Undo/Redo (100 steps)

renderer/
├── opengl_renderer.py   # ModernGL Context, Shader compilation, Camera
├── cube_mesh.py         # Rounded Box geometry, Instanced Rendering matrices
└── shaders/             # GLSL vertex/fragment shaders

input/
├── gamepad_handler.py   # pygame.joystick wrapper, deadzone: 0.15
├── keyboard_handler.py  # pygame.key listener
└── input_router.py      # Input merging & priority management

animation/
└── animator.py          # Rotation queue, LERP/SLERP interpolation

ui/
└── hud.py               # pygame 2D HUD (text, timer, status)

main.py                  # Entry point & Main loop
tests/
└── unit/
    └── test_cube_logic.py # 100% coverage target
```

**Structure Decision**: 采用单项目模块化结构，严格按照功能拆分目录，确保逻辑层（core）与表现层（renderer/ui）物理隔离。

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Rounded Box Geometry | 视觉真实感 | 简单立方体边缘过于生硬，不符合高品质 3D 渲染目标 |
| Instanced Rendering | 性能优化 | 27个独立 draw call 虽可行，但 Instanced Rendering 更符合 ModernGL 最佳实践且利于维持 60fps |
