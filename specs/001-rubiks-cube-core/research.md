# Research: Rubik's Cube Algorithm & ModernGL Rendering

## Phase 0: Algorithm Research

### Decision: Singmaster Notation + Rotation Matrices
- **Choice**: 使用 Singmaster 记谱法 (U, D, L, R, F, B) 作为逻辑层接口，内部使用 3x3x3 坐标系统或 6x9 颜色矩阵。
- **Rationale**: Singmaster 是魔方界的标准，易于与现有打乱算法（Scramble）集成。
- **Alternatives**: 
    - **Facelet Model**: 纯 54 色块线性数组。虽简单但旋转逻辑编写较复杂，不如坐标旋转直观。

### Decision: Quaternion-based Rotation for Animation
- **Choice**: 动画层使用四元数（Quaternions）或 3x3 旋转矩阵配合 SLERP/LERP 进行插值。
- **Rationale**: 避免欧拉角（Euler Angles）可能导致的万向节死锁（Gimbal Lock），且在 3D 空间中插值更平滑。

## Phase 0: Rendering Research

### Decision: ModernGL Context + Instanced Rendering
- **Choice**: 使用 ModernGL 创建核心配置文件，并利用 `instance_buffer` 传递 27 个小方块的平移和旋转矩阵。
- **Rationale**: 显著减少 CPU 与 GPU 之间的通信（Draw Calls），是维持 60fps 的关键。
- **Alternatives**:
    - **PyOpenGL**: 虽更底层，但代码冗长且易出错，ModernGL 封装了大量样板代码，提升开发效率。

### Decision: Blinn-Phong Shading
- **Choice**: 片段着色器实现 Blinn-Phong 光照模型，支持单光源（平行光）和环境光。
- **Rationale**: 在 Python 环境下性能开销小，且能提供足够的立体感和金属/塑料质感。

## Phase 0: Input Research

### Decision: Deadzone Filtering (0.15)
- **Choice**: 手柄摇杆输入需通过 0.15 的死区过滤。
- **Rationale**: 解决大多数廉价或老旧手柄存在的“漂移”问题，确保相机旋转平稳。
