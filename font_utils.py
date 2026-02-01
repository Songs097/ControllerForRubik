import os
import pygame


def load_font(size):
    """尝试加载常见的中文系统字体，找不到则回退到默认字体。

    返回 pygame.font.Font 对象；会在控制台打印实际使用的字体路径或回退提示。
    """
    candidates = [
        r"C:\Windows\Fonts\msyh.ttf",  # Microsoft YaHei
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\simsun.ttc",
        # 允许项目内提供字体：相对于本文件夹的 fonts 子目录
        os.path.join(os.path.dirname(__file__), "fonts", "NotoSansSC-Regular.ttf"),
    ]

    for p in candidates:
        try:
            if p and os.path.exists(p):
                f = pygame.font.Font(p, size)
                print(f"使用字体: {p}")
                return f
        except Exception:
            # 忽略加载错误，尝试下一个候选
            pass

    # 回退到默认字体
    print("未找到候选中文字体，使用默认字体（可能不支持中文显示）")
    return pygame.font.Font(None, size)
