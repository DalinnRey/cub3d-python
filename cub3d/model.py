from dataclasses import dataclass
from pathlib import Path

# Тип RGB-цвета: красный, зелёный, синий.
Color = tuple[int, int, int]


@dataclass(frozen=True, slots=True)
class Player:
    """Положение игрока и параметры камеры."""

    x: float
    y: float

    # Направление взгляда.
    dir_x: float
    dir_y: float

    # Плоскость камеры определяет угол обзора.
    plane_x: float
    plane_y: float


@dataclass(frozen=True, slots=True)
class Scene:
    """Все данные, необходимые для отображения игровой сцены."""

    # Карта представлена строками символов.
    grid: tuple[str, ...]

    # Пути к текстурам четырёх стен.
    textures: dict[str, Path]

    # Цвета пола и потолка.
    floor_color: Color
    ceiling_color: Color

    # Начальное положение игрока.
    player: Player

    @property
    def width(self) -> int:
        """Возвращает ширину карты."""
        return len(self.grid[0]) if self.grid else 0

    @property
    def height(self) -> int:
        """Возвращает высоту карты."""
        return len(self.grid)
