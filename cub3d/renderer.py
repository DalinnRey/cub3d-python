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


# Текущая поверхность игрового окна.
_display: pygame.Surface | None = None

# Часы для ограничения FPS и измерения времени кадра.
_clock: pygame.time.Clock | None = None


def open_window(
    width: int = SCREEN_WIDTH,
    height: int = SCREEN_HEIGHT,
    title: str = "cub3D",
) -> None:
    """Создаёт игровое окно и инициализирует Pygame."""

    global _display, _clock

    if width <= 0 or height <= 0:
        raise ValueError("размеры окна должны быть положительными")

    pygame.init()

    _display = pygame.display.set_mode((width, height))
    pygame.display.set_caption(title)

    _clock = pygame.time.Clock()


def process_events() -> bool:
    """Обрабатывает события окна и клавишу выхода."""

    for event in pygame.event.get():
        # Закрытие окна завершает игровой цикл.
        if event.type == pygame.QUIT:
            return False

        # Клавиша Esc также завершает программу.
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return False

    return True


def get_player_controls() -> tuple[float, float, float]:
    """Возвращает команды движения и поворота игрока."""

    # Получаем состояние клавиш на текущем кадре.
    keys = pygame.key.get_pressed()

    # W/S — движение вперёд и назад.
    forward = float(keys[pygame.K_w]) - float(keys[pygame.K_s])

    # D/A — перемещение вправо и влево.
    strafe = float(keys[pygame.K_d]) - float(keys[pygame.K_a])

    # Стрелки — поворот камеры.
    rotation = float(keys[pygame.K_RIGHT]) - float(keys[pygame.K_LEFT])

    return forward, strafe, rotation


def render_display(scene: Scene) -> None:
    """Отрисовывает сцену непосредственно в игровом окне."""

    if _display is None:
        raise RuntimeError("игровое окно ещё не создано")

    render_frame(scene, _display)


def present() -> None:
    """Показывает отрисованный кадр на экране."""

    if _display is None:
        raise RuntimeError("игровое окно ещё не создано")

    pygame.display.flip()


def tick(fps_limit: int = 60) -> float:
    """Ограничивает FPS и возвращает время предыдущего кадра в секундах."""

    if _clock is None:
        raise RuntimeError("игровые часы ещё не созданы")

    return _clock.tick(fps_limit) / 1000.0


def get_fps() -> float:
    """Возвращает измеренную частоту кадров."""

    if _clock is None:
        return 0.0

    return _clock.get_fps()


def set_window_caption(title: str) -> None:
    """Обновляет заголовок игрового окна."""

    pygame.display.set_caption(title)


def close_window() -> None:
    """Завершает работу Pygame и освобождает ресурсы."""

    global _display, _clock

    pygame.quit()

    _display = None
    _clock = None
