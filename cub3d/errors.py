class CubError(Exception):
    """Базовая ошибка приложения cub3D."""


class SceneFormatError(CubError):
    """Ошибка формата файла сцены .cub."""


class RaycastError(CubError):
    """Ошибка при поиске стены алгоритмом DDA."""
