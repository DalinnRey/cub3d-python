from pathlib import Path

import pytest

from cub3d.errors import SceneFormatError
from cub3d.parser import parse_scene

# Простая корректная карта 5x5.
VALID_MAP = [
    "11111",
    "10001",
    "10N01",
    "10001",
    "11111",
]

# Пути к четырём текстурам.
TEXTURES = {
    "NO": "textures/north.png",
    "SO": "textures/south.png",
    "WE": "textures/west.png",
    "EA": "textures/east.png",
}


def create_scene(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    map_rows: list[str] | None = None,
    floor_color: str = "60,60,70",
    missing_texture: str | None = None,
    omit_element: str | None = None,
    duplicate_header: bool = False,
    trailing_blank_lines: int = 0,
) -> Path:
    """Создаёт временную сцену для тестирования парсера."""

    # Переключаем рабочую директорию на временную папку теста.
    monkeypatch.chdir(tmp_path)

    # Создаём файлы-заглушки для текстур.
    # Парсеру пока достаточно проверить их существование.
    for key, relative_path in TEXTURES.items():
        if key == missing_texture:
            continue

        texture_path = tmp_path / relative_path
        texture_path.parent.mkdir(parents=True, exist_ok=True)
        texture_path.write_bytes(b"test")

    # Формируем обязательные элементы сцены.
    elements = [
        ("NO", TEXTURES["NO"]),
        ("SO", TEXTURES["SO"]),
        ("WE", TEXTURES["WE"]),
        ("EA", TEXTURES["EA"]),
        ("F", floor_color),
        ("C", "150,190,230"),
    ]

    # При необходимости исключаем один элемент.
    lines = [f"{key} {value}" for key, value in elements if key != omit_element]

    # Добавляем повторный элемент для отдельного теста.
    if duplicate_header:
        lines.insert(1, f"NO {TEXTURES['NO']}")

    # Добавляем карту и пустые строки в конце файла.
    rows = map_rows if map_rows is not None else VALID_MAP
    lines.extend(["", *rows])
    lines.extend([""] * trailing_blank_lines)

    scene_path = tmp_path / "test.cub"
    scene_path.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )

    return scene_path


def test_parse_valid_scene(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет чтение корректной сцены."""

    scene_path = create_scene(tmp_path, monkeypatch)
    scene = parse_scene(scene_path)

    assert scene.width == 5
    assert scene.height == 5
    assert scene.player.x == 2.5
    assert scene.player.y == 2.5
    assert scene.floor_color == (60, 60, 70)
    assert scene.ceiling_color == (150, 190, 230)
    assert set(scene.textures) == {"NO", "SO", "WE", "EA"}


@pytest.mark.parametrize(
    ("direction", "expected_dir", "expected_plane"),
    [
        ("N", (0.0, -1.0), (0.65, 0.0)),
        ("S", (0.0, 1.0), (-0.65, 0.0)),
        ("E", (1.0, 0.0), (0.0, 0.65)),
        ("W", (-1.0, 0.0), (0.0, -0.65)),
    ],
)
def test_parse_player_direction(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    direction: str,
    expected_dir: tuple[float, float],
    expected_plane: tuple[float, float],
) -> None:
    """Проверяет начальное направление игрока."""

    map_rows = [
        "11111",
        "10001",
        f"10{direction}01",
        "10001",
        "11111",
    ]

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        map_rows=map_rows,
    )

    player = parse_scene(scene_path).player

    assert (player.dir_x, player.dir_y) == expected_dir
    assert (player.plane_x, player.plane_y) == expected_plane


def test_parse_color_with_spaces(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет обработку пробелов вокруг RGB-значений."""

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        floor_color=" 1, 2, 255 ",
    )

    assert parse_scene(scene_path).floor_color == (1, 2, 255)


def test_parse_color_wrong_component_count(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет ошибку при неправильном количестве компонентов."""

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        floor_color="60,70",
    )

    with pytest.raises(SceneFormatError, match="три числа"):
        parse_scene(scene_path)


def test_parse_color_non_integer(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет ошибку при нецелом значении цвета."""

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        floor_color="60,abc,70",
    )

    with pytest.raises(SceneFormatError, match="нецелое число"):
        parse_scene(scene_path)


@pytest.mark.parametrize(
    "color",
    ["-1,60,70", "256,60,70"],
)
def test_parse_color_out_of_range(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    color: str,
) -> None:
    """Проверяет границы допустимых значений RGB."""

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        floor_color=color,
    )

    with pytest.raises(SceneFormatError, match="от 0 до 255"):
        parse_scene(scene_path)


def test_parse_scene_without_player(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет отсутствие стартовой позиции."""

    map_rows = [
        "11111",
        "10001",
        "10001",
        "10001",
        "11111",
    ]

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        map_rows=map_rows,
    )

    with pytest.raises(SceneFormatError, match="отсутствует стартовая позиция"):
        parse_scene(scene_path)


def test_parse_scene_with_multiple_players(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет наличие нескольких стартовых позиций."""

    map_rows = [
        "11111",
        "1N0S1",
        "10001",
        "10001",
        "11111",
    ]

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        map_rows=map_rows,
    )

    with pytest.raises(SceneFormatError, match="несколько стартовых позиций"):
        parse_scene(scene_path)


def test_parse_scene_invalid_symbol(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет недопустимый символ игровой карты."""

    map_rows = [
        "11111",
        "10001",
        "10N21",
        "10001",
        "11111",
    ]

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        map_rows=map_rows,
    )

    with pytest.raises(SceneFormatError, match="недопустимый символ"):
        parse_scene(scene_path)


def test_parse_scene_open_edge(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет незамкнутую карту по краю."""

    map_rows = [
        "11011",
        "11111",
        "11N11",
        "11111",
        "11111",
    ]

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        map_rows=map_rows,
    )

    with pytest.raises(SceneFormatError, match="находится на краю"):
        parse_scene(scene_path)


def test_parse_scene_diagonal_open_space(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет соприкосновение с пустотой по диагонали."""

    map_rows = [
        "111111",
        "111111",
        "1100N1",
        "11111",
        "111111",
    ]

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        map_rows=map_rows,
    )

    with pytest.raises(SceneFormatError, match="граничит с пустотой"):
        parse_scene(scene_path)


def test_parse_scene_empty_line_inside_map(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет запрет пустых строк внутри карты."""

    map_rows = [
        "11111",
        "10001",
        "",
        "10N01",
        "11111",
    ]

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        map_rows=map_rows,
    )

    with pytest.raises(SceneFormatError, match="пустая строка внутри карты"):
        parse_scene(scene_path)


def test_parse_scene_trailing_empty_lines(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет игнорирование пустых строк в конце файла."""

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        trailing_blank_lines=3,
    )

    scene = parse_scene(scene_path)

    assert scene.width == 5
    assert scene.height == 5


def test_parse_scene_missing_texture(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет отсутствие файла текстуры."""

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        missing_texture="EA",
    )

    with pytest.raises(SceneFormatError, match="текстура не найдена"):
        parse_scene(scene_path)


def test_parse_texture_relative_to_scene_directory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет поиск текстуры относительно файла сцены."""

    scene_path = create_scene(tmp_path, monkeypatch)

    other_directory = tmp_path / "other"
    other_directory.mkdir()
    monkeypatch.chdir(other_directory)

    scene = parse_scene(scene_path)

    assert scene.textures["NO"] == (tmp_path / TEXTURES["NO"]).resolve()


def test_parse_valid_irregular_map(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет обработку карты с разной длиной строк."""

    map_rows = [
        "111111",
        "111111",
        "10011",
        "10N11",
        "111111",
    ]

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        map_rows=map_rows,
    )

    scene = parse_scene(scene_path)

    assert scene.width == 6
    assert scene.grid[2] == "10011 "
    assert scene.grid[3] == "10011 "


def test_parse_scene_duplicate_header(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет повторное объявление элемента."""

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        duplicate_header=True,
    )

    with pytest.raises(SceneFormatError, match="указан повторно"):
        parse_scene(scene_path)


def test_parse_scene_missing_element(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет отсутствие обязательного элемента."""

    scene_path = create_scene(
        tmp_path,
        monkeypatch,
        omit_element="C",
    )

    with pytest.raises(SceneFormatError):
        parse_scene(scene_path)
