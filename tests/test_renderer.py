from pathlib import Path

import pytest

from cub3d.model import Scene
from cub3d.parser import parse_scene
from cub3d.renderer import (
    WALL_COLOR_LIGHT,
    create_surface,
    render_frame,
)


@pytest.fixture(scope="module")
def scene() -> Scene:
    """Загружает тестовую сцену."""

    scene_path = Path(__file__).resolve().parents[1] / "maps" / "simple.cub"
    return parse_scene(scene_path)


def test_create_surface() -> None:
    """Проверяет создание поверхности нужного размера."""

    surface = create_surface(960, 600)

    assert surface.get_size() == (960, 600)


@pytest.mark.parametrize(
    ("width", "height"),
    [
        (0, 600),
        (960, 0),
        (-1, 600),
    ],
)
def test_create_surface_invalid_size(width: int, height: int) -> None:
    """Проверяет обработку неправильных размеров поверхности."""

    with pytest.raises(ValueError):
        create_surface(width, height)


def test_render_floor_and_ceiling(scene: Scene) -> None:
    """Проверяет цвета потолка и пола."""

    surface = create_surface(960, 600)

    render_frame(scene, surface)

    # В верхней части экрана должен быть потолок.
    assert surface.get_at((10, 10))[:3] == scene.ceiling_color

    # В нижней части экрана должен быть пол.
    assert surface.get_at((10, 590))[:3] == scene.floor_color


def test_render_center_wall_height(scene: Scene) -> None:
    """Проверяет высоту стены в центре экрана."""

    surface = create_surface(960, 600)

    render_frame(scene, surface)

    # Центральный луч направлен строго на север.
    # Расстояние до стены составляет 1.5 клетки.
    # Высота полосы: 600 / 1.5 = 400 пикселей.
    #
    # Следовательно, полоса занимает строки 100–499.

    assert surface.get_at((480, 99))[:3] == scene.ceiling_color

    assert surface.get_at((480, 100))[:3] == WALL_COLOR_LIGHT
    assert surface.get_at((480, 300))[:3] == WALL_COLOR_LIGHT
    assert surface.get_at((480, 499))[:3] == WALL_COLOR_LIGHT

    assert surface.get_at((480, 500))[:3] == scene.floor_color
