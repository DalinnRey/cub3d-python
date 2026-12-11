from math import hypot, pi

import pytest

from cub3d.model import Player, Scene
from cub3d.movement import move_player, rotate_player

# Небольшая закрытая карта для проверки движения.
GRID = (
    "111111",
    "100001",
    "100001",
    "100001",
    "111111",
)


def make_player(
    x: float = 2.5,
    y: float = 2.5,
    dir_x: float = 0.0,
    dir_y: float = -1.0,
) -> Player:
    """Создаёт игрока с заданными координатами и направлением."""

    # Плоскость камеры всегда перпендикулярна направлению взгляда.
    return Player(
        x=x,
        y=y,
        dir_x=dir_x,
        dir_y=dir_y,
        plane_x=-dir_y * 0.65,
        plane_y=dir_x * 0.65,
    )


def make_scene(player: Player) -> Scene:
    """Создаёт тестовую сцену."""

    return Scene(
        grid=GRID,
        textures={},
        floor_color=(60, 60, 70),
        ceiling_color=(150, 190, 230),
        player=player,
    )


def test_move_forward() -> None:
    """Игрок должен перемещаться вперёд."""

    player = make_player()
    scene = make_scene(player)

    moved = move_player(scene, forward=1.0, strafe=0.0, delta_time=0.1)

    assert moved.x == pytest.approx(2.5)
    assert moved.y == pytest.approx(2.2)


def test_diagonal_movement_is_normalized() -> None:
    """Диагональное движение не должно быть быстрее обычного."""

    player = make_player()
    scene = make_scene(player)

    moved = move_player(scene, forward=1.0, strafe=1.0, delta_time=0.1)

    distance = hypot(moved.x - player.x, moved.y - player.y)

    assert distance == pytest.approx(0.3)


def test_player_cannot_move_through_wall() -> None:
    """Игрок не должен проходить сквозь стену."""

    # Игрок смотрит на запад, рядом находится внешняя стена.
    player = make_player(x=1.5, y=2.5, dir_x=-1.0, dir_y=0.0)
    scene = make_scene(player)

    moved = move_player(scene, forward=1.0, strafe=0.0, delta_time=0.5)

    assert moved.x == pytest.approx(1.5)
    assert moved.y == pytest.approx(2.5)


def test_player_can_slide_along_wall() -> None:
    """При столкновении с боковой стеной игрок может двигаться вдоль неё."""

    player = make_player(x=4.5, y=2.5)
    scene = make_scene(player)

    moved = move_player(scene, forward=1.0, strafe=1.0, delta_time=0.3)

    # Движение вправо заблокировано стеной.
    assert moved.x == pytest.approx(4.5)

    # Движение вперёд по свободному направлению сохранилось.
    assert moved.y < player.y


def test_rotate_player() -> None:
    """Поворот на 90 градусов должен изменить направление взгляда."""

    player = make_player()

    rotated = rotate_player(player, pi / 2)

    assert rotated.dir_x == pytest.approx(1.0)
    assert rotated.dir_y == pytest.approx(0.0)

    # Плоскость камеры тоже должна повернуться.
    assert rotated.plane_x == pytest.approx(0.0)
    assert rotated.plane_y == pytest.approx(0.65)
