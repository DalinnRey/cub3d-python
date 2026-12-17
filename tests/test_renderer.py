from pathlib import Path

import pytest

from cub3d.model import Scene
from cub3d.parser import parse_scene
from cub3d.renderer import (
    _load_texture,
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
    """Проверяет высоту стены и отрисовку её текстуры."""

    surface = create_surface(960, 600)

    render_frame(scene, surface)

    # Центральный луч направлен строго на север.
    # Расстояние до стены составляет 1.5 клетки.
    # Высота полосы: 600 / 1.5 = 400 пикселей.
    # Следовательно, полоса занимает строки 100–499.

    # Загружаем северную текстуру, в которую должен попасть луч.
    texture = _load_texture(scene.textures["NO"])
    texture_width, texture_height = texture.get_size()

    # Центральный луч попадает в середину текстуры.
    texture_x = int(0.5 * texture_width)

    # Для северной стены координата отражается.
    texture_x = texture_width - texture_x - 1

    # Получаем ожидаемые цвета в начале, середине и конце текстуры.
    expected_top = texture.get_at((texture_x, 0))[:3]
    expected_middle = texture.get_at((texture_x, texture_height // 2))[:3]
    expected_bottom = texture.get_at((texture_x, texture_height - 1))[:3]

    # До начала стены должен оставаться потолок.
    assert surface.get_at((480, 99))[:3] == scene.ceiling_color

    # Проверяем три точки текстурированной стены.
    assert surface.get_at((480, 100))[:3] == expected_top
    assert surface.get_at((480, 300))[:3] == expected_middle
    assert surface.get_at((480, 499))[:3] == expected_bottom

    # После стены должен начинаться пол.
    assert surface.get_at((480, 500))[:3] == scene.floor_color


def test_load_texture(scene: Scene) -> None:
    """Проверяет загрузку текстуры и работу кеширования."""

    texture_path = scene.textures["NO"]

    # Загружаем северную текстуру.
    texture = _load_texture(texture_path)

    # Проверяем, что изображение действительно загружено.
    assert texture.get_width() > 0
    assert texture.get_height() > 0

    # Повторный вызов должен вернуть тот же объект из кеша.
    cached_texture = _load_texture(texture_path)

    assert cached_texture is texture
