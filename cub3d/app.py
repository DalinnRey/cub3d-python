from .model import Scene
from .renderer import (
    close_window,
    get_fps,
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
                # Ограничиваем частоту кадров.
                tick(60)

                # Проверяем события окна.
                running = process_events()

                if not running:
                    break

                # Рисуем текущую игровую сцену.
                render_display(self.scene)

                # Показываем готовый кадр.
                present()

                # Выводим FPS в заголовок окна.
                fps = get_fps()
                set_window_caption(f"cub3D | {fps:.1f} FPS")

        finally:
            # Закрываем Pygame даже при завершении цикла.
            close_window()
