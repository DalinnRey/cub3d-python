from dataclasses import replace
from time import perf_counter

from .model import Scene
from .movement import ROTATION_SPEED, move_player, rotate_player
from .renderer import (
    close_window,
    get_fps,
    get_player_controls,
    open_window,
    present,
    process_events,
    render_display,
    set_window_caption,
    tick,
)


class App:
    """Управляет игровым процессом."""

    def __init__(self, scene: Scene) -> None:
        self.scene = scene

    def run(self) -> None:
        """Запускает основной игровой цикл."""

        # Создаём игровое окно.
        open_window()

        try:
            running = True

            # Основной игровой цикл.
            while running:
                # Получаем время прошедшего кадра.
                delta_time = tick(60)

                # Проверяем события окна.
                running = process_events()

                if not running:
                    break

                # Получаем команды с клавиатуры.
                forward, strafe, rotation = get_player_controls()

                # Выполняем перемещение с проверкой стен.
                player = move_player(
                    self.scene,
                    forward,
                    strafe,
                    delta_time,
                )

                # Поворачиваем камеру с учётом времени кадра.
                player = rotate_player(
                    player,
                    rotation * ROTATION_SPEED * delta_time,
                )

                # Создаём новую сцену с обновлённым игроком.
                self.scene = replace(self.scene, player=player)

                # Измеряем время непосредственной отрисовки кадра.
                render_start = perf_counter()
                render_display(self.scene)
                render_time_ms = (perf_counter() - render_start) * 1000

                # Показываем готовый кадр.
                present()

                # Выводим FPS в заголовок окна.
                fps = get_fps()
                set_window_caption(
                    f"cub3D | {fps:.1f} FPS | Render: {render_time_ms:.2f} ms"
                )

        finally:
            # Освобождаем ресурсы Pygame.
            close_window()
