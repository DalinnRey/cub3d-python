"""Вспомогательный скрипт для профилирования рендерера."""

import sys
from pathlib import Path

import pygame

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from cub3d.parser import parse_scene
from cub3d.renderer import create_surface, render_frame


def main() -> None:
    """Рендерит сцену, сохраняет PNG и позволяет профилировать процесс."""

    if len(sys.argv) != 3:
        print("Usage: python tools/render_png.py <scene.cub> <output.png>")
        raise SystemExit(2)

    scene_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    scene = parse_scene(scene_path)

    pygame.init()

    try:
        surface = create_surface(960, 600)

        # Прогреваем рендерер перед измерениями.
        for _ in range(10):
            render_frame(scene, surface)

        # Выполняем серию кадров для профилирования.
        for _ in range(100):
            render_frame(scene, surface)

        # Сохраняем последний отрисованный кадр.
        pygame.image.save(surface, str(output_path))

    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
