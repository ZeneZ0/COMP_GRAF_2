import math


class Transform:
    """Класс с методами преобразований"""

    @staticmethod
    def translate_point(point, dx, dy):
        """Перемещение точки"""
        return (point[0] + dx, point[1] + dy)

    @staticmethod
    def rotate_point(point, center, angle):
        """Поворот точки вокруг центра"""
        # Перенос в начало координат
        x = point[0] - center[0]
        y = point[1] - center[1]

        # Матрица поворота
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)

        # Применяем поворот
        x_new = x * cos_a - y * sin_a
        y_new = x * sin_a + y * cos_a

        # Возвращаем обратно
        return (x_new + center[0], y_new + center[1])

    @staticmethod
    def scale_point(point, center, scale):
        """Масштабирование точки"""
        x = point[0] - center[0]
        y = point[1] - center[1]

        x_new = x * scale
        y_new = y * scale

        return (x_new + center[0], y_new + center[1])

    @staticmethod
    def reflect_x(point, center, *args):
        """Отражение относительно оси X (горизонтальной)"""
        # Ось X проходит через центр, отражаем по Y
        y = point[1] - center[1]
        return (point[0], center[1] - y)

    @staticmethod
    def reflect_y(point, center, *args):
        """Отражение относительно оси Y (вертикальной)"""
        x = point[0] - center[0]
        return (center[0] - x, point[1])