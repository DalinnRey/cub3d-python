from dataclasses import replace
from math import cos, floor, hypot, sin

from .model import Player, Scene

# Скорость перемещения игрока в клетках карты за секунду.
PLAYER_SPEED = 3.0

# Скорость поворота камеры в радианах за секунду.
ROTATION_SPEED = 2.0

# Радиус игрока для проверки столкновений со стенами.
PLAYER_RADIUS = 0.2


def _is_blocked(grid: tuple[str, ...], x: float, y: float) -> bool:
    """Проверяет, находится ли точка внутри стены или за пределами карты."""

    # floor корректно обрабатывает и отрицательные координаты.
    cell_x = floor(x)
    cell_y = floor(y)

    if cell_y < 0 or cell_y >= len(grid):
        return True

    if cell_x < 0 or cell_x >= len(grid[cell_y]):
        return True

    # Только клетка пола считается проходимой.
    return grid[cell_y][cell_x] != "0"


def _collides(grid: tuple[str, ...], x: float, y: float) -> bool:
    """Проверяет столкновение игрока со стенами с учётом его радиуса."""

    radius = PLAYER_RADIUS

    # Проверяем четыре угла условной прямоугольной области игрока.
    for offset_x in (-radius, radius):
        for offset_y in (-radius, radius):
            if _is_blocked(grid, x + offset_x, y + offset_y):
                return True

    return False


def move_player(
    scene: Scene,
    forward: float,
    strafe: float,
    delta_time: float,
) -> Player:
    """Перемещает игрока с проверкой столкновений."""

    if delta_time < 0:
        raise ValueError("время кадра не может быть отрицательным")

    player = scene.player

    # Вычисляем направление движения относительно взгляда игрока.
    move_x = player.dir_x * forward - player.dir_y * strafe
    move_y = player.dir_y * forward + player.dir_x * strafe

    # Нормализуем диагональное движение, чтобы оно не было быстрее.
    length = hypot(move_x, move_y)

    if length == 0:
        return player

    if length > 1.0:
        move_x /= length
        move_y /= length

    # Учитываем время кадра: скорость не зависит от FPS.
    distance = PLAYER_SPEED * delta_time

    dx = move_x * distance
    dy = move_y * distance

    new_x = player.x
    new_y = player.y

    # Сначала проверяем движение по горизонтальной оси.
    # Если впереди стена, координата X не изменится.
    if not _collides(scene.grid, player.x + dx, player.y):
        new_x = player.x + dx

    # Затем отдельно проверяем вертикальную ось.
    # Это позволяет скользить вдоль стены.
    if not _collides(scene.grid, new_x, player.y + dy):
        new_y = player.y + dy

    # Player неизменяемый, поэтому создаём его обновлённую копию.
    return replace(player, x=new_x, y=new_y)


def rotate_player(player: Player, angle: float) -> Player:
    """Поворачивает направление взгляда и плоскость камеры."""

    cos_angle = cos(angle)
    sin_angle = sin(angle)

    # Одновременно поворачиваем направление взгляда.
    new_dir_x = player.dir_x * cos_angle - player.dir_y * sin_angle
    new_dir_y = player.dir_x * sin_angle + player.dir_y * cos_angle

    # Поворачиваем плоскость камеры на тот же угол.
    new_plane_x = player.plane_x * cos_angle - player.plane_y * sin_angle
    new_plane_y = player.plane_x * sin_angle + player.plane_y * cos_angle

    return replace(
        player,
        dir_x=new_dir_x,
        dir_y=new_dir_y,
        plane_x=new_plane_x,
        plane_y=new_plane_y,
    )
