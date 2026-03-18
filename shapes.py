import math
import pygame
from config import SELECTED, HIGHLIGHT


class Shape:
    """Базовый класс для всех фигур"""

    def __init__(self, color, thickness, fill):
        self.color = color
        self.thickness = thickness
        self.fill = fill

    def draw(self, surface):
        """Отрисовка фигуры"""
        pass

    def contains_point(self, point):
        """Проверка, содержит ли фигура точку"""
        return False

    def get_center(self):
        """Возвращает центр фигуры"""
        return (0, 0)

    def transform(self, transform_func, center, *args):
        """Применяет преобразование к фигуре"""
        pass

    def copy(self):
        """Создает копию фигуры"""
        pass


class Ellipse(Shape):
    """Класс эллипса с поддержкой поворота"""

    def __init__(self, center_x, center_y, radius_x, radius_y, color, thickness, fill, angle=0):
        super().__init__(color, thickness, fill)
        self.center_x = center_x
        self.center_y = center_y
        self.radius_x = radius_x
        self.radius_y = radius_y
        self.angle = angle  # Угол поворота в радианах

    def get_points(self, num_segments=32):
        """Возвращает аппроксимированные точки эллипса для отрисовки"""
        points = []
        for i in range(num_segments):
            # Угол в параметрическом уравнении эллипса
            t = 2 * math.pi * i / num_segments

            # Точка на эллипсе без поворота
            x = self.radius_x * math.cos(t)
            y = self.radius_y * math.sin(t)

            # Поворачиваем точку на угол эллипса
            cos_a = math.cos(self.angle)
            sin_a = math.sin(self.angle)
            x_rot = x * cos_a - y * sin_a
            y_rot = x * sin_a + y * cos_a

            # Смещаем в центр
            points.append((self.center_x + x_rot, self.center_y + y_rot))

        return points

    def draw(self, surface):
        points = self.get_points()
        if len(points) > 2:
            if self.fill:
                pygame.draw.polygon(surface, self.color, points)
            else:
                pygame.draw.polygon(surface, self.color, points, self.thickness)

    def contains_point(self, point):
        # Приводим точку к локальным координатам эллипса
        x, y = point
        dx = x - self.center_x
        dy = y - self.center_y

        # Поворачиваем точку обратно на угол эллипса
        cos_a = math.cos(-self.angle)
        sin_a = math.sin(-self.angle)
        x_local = dx * cos_a - dy * sin_a
        y_local = dx * sin_a + dy * cos_a

        # Проверяем по каноническому уравнению эллипса
        return (x_local / self.radius_x) ** 2 + (y_local / self.radius_y) ** 2 <= 1

    def get_center(self):
        return (self.center_x, self.center_y)

    def transform(self, transform_func, center, *args):
        # Для поворота
        if transform_func.__name__ == "rotate_point":
            # Поворачиваем центр
            new_center = transform_func((self.center_x, self.center_y), center, *args)
            self.center_x, self.center_y = new_center
            # Увеличиваем угол поворота эллипса
            self.angle += args[0]  # Добавляем угол поворота

        # Для масштабирования
        elif transform_func.__name__ == "scale_point":
            new_center = transform_func((self.center_x, self.center_y), center, *args)
            self.center_x, self.center_y = new_center
            self.radius_x *= args[0]
            self.radius_y *= args[0]

        # Для отражения
        elif transform_func.__name__ in ["reflect_x", "reflect_y"]:
            new_center = transform_func((self.center_x, self.center_y), center)
            self.center_x, self.center_y = new_center
            # При отражении угол может меняться, но для простоты пока оставим так

    def copy(self):
        return Ellipse(self.center_x, self.center_y, self.radius_x, self.radius_y,
                       self.color, self.thickness, self.fill, self.angle)


class Polygon(Shape):
    """Класс правильного многоугольника"""

    def __init__(self, center_x, center_y, radius, sides, color, thickness, fill):
        super().__init__(color, thickness, fill)
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
        self.sides = sides

    def get_points(self):
        """Возвращает список вершин многоугольника"""
        points = []
        for i in range(self.sides):
            angle = 2 * math.pi * i / self.sides
            x = self.center_x + self.radius * math.cos(angle)
            y = self.center_y + self.radius * math.sin(angle)
            points.append((x, y))
        return points

    def draw(self, surface):
        points = self.get_points()
        if self.fill:
            pygame.draw.polygon(surface, self.color, points)
        else:
            pygame.draw.polygon(surface, self.color, points, self.thickness)

    def contains_point(self, point):
        # Алгоритм ray casting для определения точки внутри полигона
        x, y = point
        points = self.get_points()
        inside = False

        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]

            # Проверяем пересечение луча с ребром
            if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1):
                inside = not inside

        return inside

    def get_center(self):
        return (self.center_x, self.center_y)

    def transform(self, transform_func, center, *args):
        """Применяет преобразование к фигуре"""

        # Для поворота - вращаем все вершины
        if transform_func.__name__ == "rotate_point":
            # Получаем текущие вершины
            points = self.get_points()
            new_points = []

            # Поворачиваем каждую вершину вокруг общего центра группы
            for point in points:
                new_point = transform_func(point, center, *args)
                new_points.append(new_point)

            # Вычисляем новый центр как среднее новых вершин
            avg_x = sum(p[0] for p in new_points) / len(new_points)
            avg_y = sum(p[1] for p in new_points) / len(new_points)

            # Вычисляем новый радиус (среднее расстояние от центра до вершин)
            new_radius = 0
            for point in new_points:
                dist = math.sqrt((point[0] - avg_x) ** 2 + (point[1] - avg_y) ** 2)
                new_radius += dist
            new_radius /= len(new_points)

            self.center_x = avg_x
            self.center_y = avg_y
            self.radius = new_radius

        # Для масштабирования
        elif transform_func.__name__ == "scale_point":
            if args:
                new_center = transform_func((self.center_x, self.center_y), center, *args)
                self.center_x, self.center_y = new_center
                self.radius *= args[0]

        # Для отражения
        elif transform_func.__name__ in ["reflect_x", "reflect_y"]:
            new_center = transform_func((self.center_x, self.center_y), center)
            self.center_x, self.center_y = new_center
            # Радиус не меняется

    def copy(self):
        return Polygon(self.center_x, self.center_y, self.radius, self.sides,
                       self.color, self.thickness, self.fill)