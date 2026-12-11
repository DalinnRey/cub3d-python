import struct
import zlib
from pathlib import Path

# Все текстуры будут сохраняться в папку textures.
TEXTURE_DIR = Path(__file__).resolve().parents[1] / "textures"

SIZE = 64


def make_chunk(chunk_type: bytes, data: bytes) -> bytes:
    """Создаёт блок PNG с контрольной суммой."""
    return (
        struct.pack(">I", len(data))
        + chunk_type
        + data
        + struct.pack(">I", zlib.crc32(chunk_type + data) & 0xFFFFFFFF)
    )


def create_texture(
    filename: str,
    base_color: tuple[int, int, int],
    mortar_color: tuple[int, int, int],
) -> None:
    """Создаёт простую кирпичную текстуру PNG."""

    pixels = bytearray()

    for y in range(SIZE):
        # Нулевой фильтр PNG для каждой строки.
        pixels.append(0)

        for x in range(SIZE):
            # Смещаем кирпичи в соседних рядах.
            shift = 16 if (y // 16) % 2 else 0
            brick_x = (x + shift) % 32
            brick_y = y % 16

            # Проверяем, попал ли пиксель на шов между кирпичами.
            is_mortar = brick_x < 2 or brick_y < 2

            if is_mortar:
                color = mortar_color
            else:
                # Небольшие изменения яркости добавляют текстуре объём.
                shade = (x * 7 + y * 11) % 17 - 8

                color = tuple(
                    max(0, min(255, component + shade)) for component in base_color
                )

            pixels.extend(color)

    # Формируем PNG: заголовок, изображение и завершающий блок.
    header = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)

    png_data = (
        b"\x89PNG\r\n\x1a\n"
        + make_chunk(b"IHDR", header)
        + make_chunk(b"IDAT", zlib.compress(bytes(pixels)))
        + make_chunk(b"IEND", b"")
    )

    (TEXTURE_DIR / filename).write_bytes(png_data)


def main() -> None:
    TEXTURE_DIR.mkdir(exist_ok=True)

    # Для каждой стороны задаём свой оттенок кирпича.
    textures = {
        "north.png": ((170, 80, 55), (55, 48, 44)),
        "south.png": ((155, 140, 105), (65, 60, 50)),
        "west.png": ((90, 125, 155), (40, 50, 65)),
        "east.png": ((125, 150, 95), (45, 60, 40)),
    }

    for filename, colors in textures.items():
        create_texture(filename, *colors)
        print(f"Создана текстура: {filename}")


if __name__ == "__main__":
    main()
