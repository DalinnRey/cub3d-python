import sys

from cub3d.app import App
from cub3d.errors import CubError
from cub3d.parser import parse_scene


def main(argv: list[str] | None = None) -> int:
    """Точка входа в приложение."""

    # Получаем аргументы командной строки.
    if argv is None:
        argv = sys.argv[1:]

    # Программа принимает ровно один файл сцены.
    if len(argv) != 1:
        print(
            "Использование: python main.py <файл.cub>",
            file=sys.stderr,
        )
        return 2

    try:
        # Читаем и проверяем файл сцены.
        scene = parse_scene(argv[0])

        # Запускаем приложение.
        app = App(scene)
        app.run()

    except (OSError, CubError) as error:
        # Ошибки файлов и формата выводим в stderr.
        print("Error", file=sys.stderr)
        print(error, file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
