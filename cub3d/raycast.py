from dataclasses import dataclass
from math import floor, inf

from .errors import RaycastError
from .model import Player, Scene


@dataclass(frozen=True, slots=True)
class RayHit:
    """Результат пересечения луча со стеной."""

    distance: float
    side: int
    map_x: int
    map_y: int
    wall_x: float
    facing: str


def camera_x(screen_x: int, screen_width: int) -> float:
    """Вычисляет положение столбца на плоскости камеры."""

    if screen_width <= 0:
        raise ValueError("ширина экрана должна быть положительной")

    if not 0 <= screen_x < screen_width:
        raise ValueError("координата столбца вне экрана")

    return 2.0 * screen_x / screen_width - 1.0


def ray_direction(
    player: Player,
    cam_x: float,
) -> tuple[float, float]:
    """Вычисляет направление луча для выбранного столбца."""

    ray_x = player.dir_x + player.plane_x * cam_x
    ray_y = player.dir_y + player.plane_y * cam_x

    return ray_x, ray_y


def wall_facing(side: int, ray_x: float, ray_y: float) -> str:
    """Определяет сторону стены, в которую попал луч."""

    if side == 0:
        if ray_x > 0:
            return "EA"
        if ray_x < 0:
            return "WE"

    elif side == 1:
        if ray_y > 0:
            return "SO"
        if ray_y < 0:
            return "NO"

    raise ValueError("не удалось определить сторону стены")


def _is_blocking(
    grid: tuple[str, ...],
    x: int,
    y: int,
) -> bool:
    """Проверяет, является ли клетка непроходимой."""

    # Выход за границы карты считаем препятствием.
    if y < 0 or y >= len(grid):
        return True

    if x < 0 or x >= len(grid[y]):
        return True

    # Всё, кроме пола, является препятствием.
    return grid[y][x] != "0"


def cast_ray(
    scene: Scene,
    ray: tuple[float, float],
) -> RayHit:
    """Находит ближайшую стену с помощью алгоритма DDA."""

    player = scene.player

    ray_x, ray_y = ray

    if ray_x == 0.0 and ray_y == 0.0:
        raise ValueError("направление луча не может быть нулевым")

    # Определяем клетку, в которой находится игрок.
    map_x = int(player.x)
    map_y = int(player.y)

    # Расстояние между соседними границами клеток.
    # При нулевой компоненте луча используем бесконечность.
    delta_dist_x = abs(1.0 / ray_x) if ray_x != 0.0 else inf
    delta_dist_y = abs(1.0 / ray_y) if ray_y != 0.0 else inf

    # Определяем направление движения по каждой оси.
    if ray_x < 0:
        step_x = -1
        side_dist_x = (player.x - map_x) * delta_dist_x
    else:
        step_x = 1
        side_dist_x = (map_x + 1.0 - player.x) * delta_dist_x

    if ray_y < 0:
        step_y = -1
        side_dist_y = (player.y - map_y) * delta_dist_y
    else:
        step_y = 1
        side_dist_y = (map_y + 1.0 - player.y) * delta_dist_y

    # 0 — пересечена вертикальная граница.
    # 1 — пересечена горизонтальная граница.
    side = 0

    # Ограничиваем число шагов, чтобы луч не мог зависнуть.
    max_steps = 2 * (scene.width + scene.height)

    for _ in range(max_steps):
        # Переходим через ближайшую границу клетки.
        if side_dist_x < side_dist_y:
            side_dist_x += delta_dist_x
            map_x += step_x
            side = 0
        else:
            side_dist_y += delta_dist_y
            map_y += step_y
            side = 1

        # Проверяем, попали ли мы в стену.
        if _is_blocking(scene.grid, map_x, map_y):
            break

    else:
        raise RaycastError("луч не встретил стену: превышено допустимое число шагов")

    # Вычисляем перпендикулярное расстояние до стены.
    if side == 0:
        distance = side_dist_x - delta_dist_x
        hit_position = player.y + distance * ray_y
    else:
        distance = side_dist_y - delta_dist_y
        hit_position = player.x + distance * ray_x

    # Дробная часть координаты попадания вдоль стены.
    wall_x = hit_position - floor(hit_position)

    # Определяем сторону света для выбора текстуры.
    facing = wall_facing(side, ray_x, ray_y)

    return RayHit(
        distance=distance,
        side=side,
        map_x=map_x,
        map_y=map_y,
        wall_x=wall_x,
        facing=facing,
    )
