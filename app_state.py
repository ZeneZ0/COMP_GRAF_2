import os
import pygame
from config import WIDTH, CANVAS_HEIGHT, WHITE, BLUE, COLORS
from shapes import Ellipse, Polygon
from transform import Transform


class AppState:
    """Состояние приложения"""

    def __init__(self):
        self.shapes = []
        self.selected_indices = []
        self.current_tool = "ellipse"
        self.current_color = BLUE
        self.thickness = 3
        self.fill_mode = False
        self.polygon_sides = 5

        # Для рисования
        self.drawing = False
        self.start_pos = None

        # Для трансформаций
        self.rotating = False
        self.last_mouse_pos = None
        self.rotation_angle = 0  # Накопленный угол поворота

    def add_shape(self, shape):
        self.shapes.append(shape)

    def remove_last(self):
        if self.shapes:
            self.shapes.pop()
            # Убираем из выделения, если нужно
            self.selected_indices = [i for i in self.selected_indices if i < len(self.shapes)]

    def clear(self):
        self.shapes = []
        self.selected_indices = []
        print("Холст очищен")

    def get_shape_count(self):
        return len(self.shapes)

    def get_selected_count(self):
        return len(self.selected_indices)

    def get_tool_name(self):
        return "Эллипс" if self.current_tool == "ellipse" else "Многоугольник"

    def set_tool(self, tool):
        self.current_tool = tool

    def find_shape_at(self, pos):
        """Находит индекс фигуры по позиции"""
        for i in range(len(self.shapes) - 1, -1, -1):
            if self.shapes[i].contains_point(pos):
                return i
        return -1

    def select_shape(self, idx, add=False):
        """Выделяет фигуру"""
        if add:
            if idx in self.selected_indices:
                self.selected_indices.remove(idx)
            else:
                self.selected_indices.append(idx)
        else:
            self.selected_indices = [idx] if idx != -1 else []

    def clear_selection(self):
        self.selected_indices = []

    def get_selected_shapes(self):
        """Возвращает список выделенных фигур"""
        return [self.shapes[i] for i in self.selected_indices if i < len(self.shapes)]

    def get_common_center(self):
        """Вычисляет общий центр выделенных фигур"""
        if not self.selected_indices:
            return None

        centers = [self.shapes[i].get_center() for i in self.selected_indices]

        avg_x = sum(c[0] for c in centers) / len(centers)
        avg_y = sum(c[1] for c in centers) / len(centers)

        return (avg_x, avg_y)

    def transform_selected(self, transform_func, *args):
        """Применяет преобразование к выделенным фигурам"""
        if not self.selected_indices:
            return

        center = self.get_common_center()
        if not center:
            return

        # Для отражения не нужно дополнительных аргументов
        if transform_func == Transform.reflect_x or transform_func == Transform.reflect_y:
            for i in self.selected_indices:
                self.shapes[i].transform(transform_func, center)
        else:
            for i in self.selected_indices:
                self.shapes[i].transform(transform_func, center, *args)

    def save_png(self):
        """Сохраняет рисунок"""
        try:
            surf = pygame.Surface((WIDTH, CANVAS_HEIGHT))
            surf.fill(WHITE)

            for shape in self.shapes:
                shape.draw(surf)

            n = 1
            while os.path.exists(f"pic{n}.png"):
                n += 1
            pygame.image.save(surf, f"pic{n}.png")
            print(f"Сохранено pic{n}.png")
        except Exception as e:
            print(f"Ошибка сохранения: {e}")