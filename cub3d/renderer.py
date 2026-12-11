import pygame

from .model import Scene
from .raycast import camera_x, cast_ray, ray_direction

# Стандартное разрешение окна.
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 600

# Цвет стен с вертикальной и горизонтальной стороны.
# side = 0 — немного темнее.
# side = 1 — немного светлее.
WALL_COLOR_DARK = (140, 140, 140)
WALL_COLOR_LIGHT = (190, 190, 190)


def create_surface(width: int, height: int) -> pygame.Surface:
    """Создаёт поверхность для отрисовки без открытия окна."""

    if width <= 0 or height <= 0:
        raise ValueError("размеры поверхности должны быть положительными")

    return pygame.Surface((width, height))


def render_frame(scene: Scene, surface: pygame.Surface) -> None:
    """Рисует один кадр игровой сцены."""

    # Получаем размеры поверхности, на которой рисуем.
    screen_width, screen_height = surface.get_size()

    # Горизонт находится посередине экрана.
    horizon = screen_height // 2

    # 1. Заливаем верхнюю половину цветом потолка.
    surface.fill(scene.ceiling_color)

    # 2. Заливаем нижнюю половину цветом пола.
    pygame.draw.rect(
        surface,
        scene.floor_color,
        (0, horizon, screen_width, screen_height - horizon),
    )

    # 3. Обрабатываем каждый столбец экрана отдельным лучом.
    for screen_x in range(screen_width):
        # Определяем положение столбца на плоскости камеры.
        cam_x = camera_x(screen_x, screen_width)

        # Вычисляем направление соответствующего луча.
        ray = ray_direction(scene.player, cam_x)

        # Находим ближайшую стену.
        hit = cast_ray(scene, ray)

        # Защищаемся от некорректного расстояния.
        if hit.distance <= 0.0:
            continue

        # Чем ближе стена, тем выше её полоса.
        line_height = max(1, int(screen_height / hit.distance))

        # Вычисляем верхнюю и нижнюю границы полосы.
        draw_start = horizon - line_height // 2
        draw_end = draw_start + line_height

        # Обрезаем полосу по границам экрана.
        clipped_start = max(0, draw_start)
        clipped_end = min(screen_height, draw_end)

        # Выбираем оттенок в зависимости от стороны стены.
        if hit.side == 0:
            wall_color = WALL_COLOR_DARK
        else:
            wall_color = WALL_COLOR_LIGHT

        # Рисуем вертикальную полосу шириной один пиксель.
        if clipped_end > clipped_start:
            pygame.draw.rect(
                surface,
                wall_color,
                (
                    screen_x,
                    clipped_start,
                    1,
                    clipped_end - clipped_start,
                ),
            )
