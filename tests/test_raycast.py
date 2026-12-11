from pathlib import Path

import pytest

from cub3d.model import Scene
from cub3d.parser import parse_scene
from cub3d.raycast import (
    camera_x,
    cast_ray,
    ray_direction,
    wall_facing,
)


@pytest.fixture(scope="module")
def scene() -> Scene:
    """Загружает тестовую сцену из maps/simple.cub."""

    scene_path = Path(__file__).resolve().parents[1] / "maps" / "simple.cub"
    return parse_scene(scene_path)


@pytest.mark.parametrize(
    ("screen_x", "screen_width", "expected"),
    [
        (0, 960, -1.0),
        (480, 960, 0.0),
        (959, 960, 2.0 * 959 / 960 - 1.0),
    ],
)
def test_camera_x(
    screen_x: int,
    screen_width: int,
    expected: float,
) -> None:
    """Проверяет положение столбцов на плоскости камеры."""

    assert camera_x(screen_x, screen_width) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("screen_x", "screen_width"),
    [
        (0, 0),
        (-1, 960),
        (960, 960),
    ],
)
def test_camera_x_invalid_coordinates(
    screen_x: int,
    screen_width: int,
) -> None:
    """Проверяет обработку некорректных координат экрана."""

    with pytest.raises(ValueError):
        camera_x(screen_x, screen_width)


def test_ray_direction_center(scene: Scene) -> None:
    """Центральный луч должен совпадать с направлением взгляда."""

    ray = ray_direction(scene.player, 0.0)

    assert ray == pytest.approx((0.0, -1.0))


def test_ray_direction_right(scene: Scene) -> None:
    """Проверяет направление луча справа от центра."""

    ray = ray_direction(scene.player, 1.0)

    assert ray == pytest.approx((0.65, -1.0))


@pytest.mark.parametrize(
    ("side", "ray_x", "ray_y", "expected"),
    [
        (0, 1.0, 0.0, "EA"),
        (0, -1.0, 0.0, "WE"),
        (1, 0.0, 1.0, "SO"),
        (1, 0.0, -1.0, "NO"),
    ],
)
def test_wall_facing(
    side: int,
    ray_x: float,
    ray_y: float,
    expected: str,
) -> None:
    """Проверяет определение четырёх сторон стен."""

    assert wall_facing(side, ray_x, ray_y) == expected


@pytest.mark.parametrize(
    ("ray", "expected_distance", "expected_side", "map_x", "map_y", "facing"),
    [
        ((0.0, -1.0), 1.5, 1, 2, 0, "NO"),
        ((0.0, 1.0), 1.5, 1, 2, 4, "SO"),
        ((1.0, 0.0), 2.5, 0, 5, 2, "EA"),
        ((-1.0, 0.0), 1.5, 0, 0, 2, "WE"),
    ],
)
def test_cast_ray_cardinal_directions(
    scene: Scene,
    ray: tuple[float, float],
    expected_distance: float,
    expected_side: int,
    map_x: int,
    map_y: int,
    facing: str,
) -> None:
    """Проверяет поиск стен по четырём основным направлениям."""

    hit = cast_ray(scene, ray)

    assert hit.distance == pytest.approx(expected_distance)
    assert hit.side == expected_side
    assert hit.map_x == map_x
    assert hit.map_y == map_y
    assert hit.facing == facing
    assert hit.wall_x == pytest.approx(0.5)


def test_cast_ray_perpendicular_distance(scene: Scene) -> None:
    """Проверяет отсутствие эффекта рыбьего глаза."""

    # Центральный луч направлен прямо на север.
    center_hit = cast_ray(scene, (0.0, -1.0))

    # Второй луч направлен под углом.
    angled_hit = cast_ray(scene, (0.65, -1.0))

    # Обе точки находятся на одной прямой стене.
    # Перпендикулярное расстояние должно совпадать.
    assert center_hit.distance == pytest.approx(1.5)
    assert angled_hit.distance == pytest.approx(1.5)

    assert angled_hit.facing == "NO"
    assert angled_hit.wall_x == pytest.approx(0.475)


def test_cast_ray_zero_direction(scene: Scene) -> None:
    """Проверяет запрет нулевого направления луча."""

    with pytest.raises(ValueError, match="не может быть нулевым"):
        cast_ray(scene, (0.0, 0.0))
