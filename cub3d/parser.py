from pathlib import Path

from .errors import SceneFormatError
from .model import Color, Player, Scene

# Четыре направления, для которых нужны текстуры.
TEXTURE_KEYS = ("NO", "SO", "WE", "EA")

# Обязательные элементы файла .cub.
REQUIRED_KEYS = ("NO", "SO", "WE", "EA", "F", "C")

# Допустимые символы игровой карты.
MAP_SYMBOLS = {"1", "0", "N", "S", "E", "W", " "}

# Направления взгляда игрока.
DIRECTIONS = {
    "N": (0.0, -1.0),
    "S": (0.0, 1.0),
    "E": (1.0, 0.0),
    "W": (-1.0, 0.0),
}

# Длина плоскости камеры для угла обзора 66 градусов.
CAMERA_PLANE_LENGTH = 0.65


def _parse_color(value: str, element: str) -> Color:
    """Проверяет и преобразует RGB-цвет из файла сцены."""

    # Разделяем три компонента цвета по запятым.
    parts = value.split(",")

    if len(parts) != 3:
        raise SceneFormatError(f"элемент {element}: цвет должен содержать три числа")

    try:
        # Преобразуем каждую часть в целое число.
        values = [int(part.strip()) for part in parts]
    except ValueError as error:
        raise SceneFormatError(
            f"элемент {element}: цвет содержит нецелое число"
        ) from error

    color: Color = (values[0], values[1], values[2])

    # Проверяем диапазон каждого компонента RGB.
    if any(component < 0 or component > 255 for component in color):
        raise SceneFormatError(
            f"элемент {element}: значения RGB должны быть от 0 до 255"
        )

    return color


def _resolve_texture(value: str, scene_path: Path) -> Path:
    """Находит текстуру и проверяет наличие PNG-файла."""

    texture_path = Path(value)

    # По заданию текстуры должны быть в формате PNG.
    if texture_path.suffix.lower() != ".png":
        raise SceneFormatError(f"текстура должна иметь формат PNG: {value}")

    # Абсолютный путь проверяем непосредственно.
    if texture_path.is_absolute():
        candidates = [texture_path]
    else:
        # Сначала ищем относительно рабочего каталога,
        # затем относительно каталога файла сцены.
        candidates = [
            Path.cwd() / texture_path,
            scene_path.parent / texture_path,
        ]

    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()

    raise SceneFormatError(f"текстура не найдена: {value}")


def _parse_map(
    lines: list[str],
    start_index: int,
) -> tuple[tuple[str, ...], Player]:
    """Проверяет карту и определяет начальное положение игрока."""

    # Убираем пустые строки только в конце файла.
    end_index = len(lines)

    while end_index > start_index and not lines[end_index - 1].strip():
        end_index -= 1

    map_lines = lines[start_index:end_index]

    if not map_lines:
        raise SceneFormatError("карта отсутствует")

    # Пустые строки внутри карты запрещены.
    for offset, row in enumerate(map_lines):
        if not row.strip():
            raise SceneFormatError(
                f"строка {start_index + offset + 1}: пустая строка внутри карты"
            )

    # Карта может быть непрямоугольной.
    # Дополняем короткие строки пробелами справа.
    width = max(len(row) for row in map_lines)
    grid = [row.ljust(width) for row in map_lines]

    # Ищем стартовую позицию игрока.
    player_position: tuple[int, int, str] | None = None

    for y, row in enumerate(grid):
        for x, symbol in enumerate(row):
            line_number = start_index + y + 1
            column_number = x + 1

            if symbol not in MAP_SYMBOLS:
                raise SceneFormatError(
                    f"строка {line_number}, колонка {column_number}: "
                    f"недопустимый символ {symbol!r} в карте"
                )

            if symbol in DIRECTIONS:
                if player_position is not None:
                    raise SceneFormatError(
                        f"строка {line_number}, колонка {column_number}: "
                        "найдено несколько стартовых позиций игрока"
                    )

                player_position = (x, y, symbol)

    if player_position is None:
        raise SceneFormatError("в карте отсутствует стартовая позиция игрока")

    # Получаем координаты и направление взгляда.
    player_x, player_y, direction = player_position

    # Игрок занимает центральную точку своей клетки.
    dir_x, dir_y = DIRECTIONS[direction]

    # Плоскость камеры перпендикулярна направлению взгляда.
    plane_x = -dir_y * CAMERA_PLANE_LENGTH
    plane_y = dir_x * CAMERA_PLANE_LENGTH

    player = Player(
        x=player_x + 0.5,
        y=player_y + 0.5,
        dir_x=dir_x,
        dir_y=dir_y,
        plane_x=plane_x,
        plane_y=plane_y,
    )

    # В модели сцены клетка игрока становится обычным полом.
    mutable_grid = [list(row) for row in grid]
    mutable_grid[player_y][player_x] = "0"

    grid_rows = tuple("".join(row) for row in mutable_grid)

    # Проверяем замкнутость карты.
    height = len(grid_rows)

    for y, row in enumerate(grid_rows):
        for x, symbol in enumerate(row):
            # Проверяем только проходимые клетки.
            if symbol != "0":
                continue

            line_number = start_index + y + 1
            column_number = x + 1

            # Проходимая клетка не должна находиться на краю карты.
            if x == 0 or y == 0 or x == width - 1 or y == height - 1:
                raise SceneFormatError(
                    f"карта не замкнута: клетка в строке "
                    f"{line_number}, колонке {column_number} находится на краю"
                )

            # Проверяем все восемь соседних клеток.
            for offset_y in (-1, 0, 1):
                for offset_x in (-1, 0, 1):
                    if offset_x == 0 and offset_y == 0:
                        continue

                    neighbor = grid_rows[y + offset_y][x + offset_x]

                    if neighbor == " ":
                        raise SceneFormatError(
                            f"карта не замкнута: клетка в строке "
                            f"{line_number}, колонке {column_number} "
                            "граничит с пустотой"
                        )

    return grid_rows, player


def parse_scene(path: str | Path) -> Scene:
    """Читает файл .cub и возвращает проверенную игровую сцену."""

    scene_path = Path(path)

    # Читаем содержимое файла.
    # Ошибки отсутствия файла намеренно не перехватываем.
    lines = scene_path.read_text(encoding="utf-8").splitlines()

    elements: dict[str, str] = {}
    map_start: int | None = None

    # Сначала обрабатываем шесть обязательных элементов.
    for index, raw_line in enumerate(lines):
        line = raw_line.strip()

        # Пустые строки между элементами разрешены.
        if not line:
            continue

        # После получения всех элементов начинается карта.
        if all(key in elements for key in REQUIRED_KEYS):
            map_start = index
            break

        parts = line.split(maxsplit=1)
        key = parts[0]

        if key not in REQUIRED_KEYS:
            raise SceneFormatError(f"строка {index + 1}: неизвестный элемент {key!r}")

        if key in elements:
            raise SceneFormatError(f"строка {index + 1}: элемент {key} указан повторно")

        if len(parts) != 2 or not parts[1].strip():
            raise SceneFormatError(
                f"строка {index + 1}: отсутствует значение элемента {key}"
            )

        elements[key] = parts[1].strip()

    # Проверяем наличие всех обязательных элементов.
    missing = [key for key in REQUIRED_KEYS if key not in elements]

    if missing:
        raise SceneFormatError(
            f"отсутствуют обязательные элементы: {', '.join(missing)}"
        )

    if map_start is None:
        raise SceneFormatError("карта отсутствует")

    # Находим текстуры.
    textures = {
        key: _resolve_texture(elements[key], scene_path) for key in TEXTURE_KEYS
    }

    # Проверяем цвета пола и потолка.
    floor_color = _parse_color(elements["F"], "F")
    ceiling_color = _parse_color(elements["C"], "C")

    # Проверяем карту и получаем игрока.
    grid, player = _parse_map(lines, map_start)

    # Создаём готовую модель сцены.
    return Scene(
        grid=grid,
        textures=textures,
        floor_color=floor_color,
        ceiling_color=ceiling_color,
        player=player,
    )
