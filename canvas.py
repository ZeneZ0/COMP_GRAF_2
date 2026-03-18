import pygame
import math
from config import WIDTH, CANVAS_HEIGHT, WHITE, SELECTED, HIGHLIGHT
from shapes import Ellipse, Polygon


class Canvas:
    """Холст для рисования"""

    def __init__(self, width, height):
        self.width = width
        self.height = height

    def draw_grid(self, surface):
        """Рисует сетку"""
        for x in range(0, self.width, 50):
            pygame.draw.line(surface, (240, 240, 240), (x, 0), (x, self.height), 1)
        for y in range(0, self.height, 50):
            pygame.draw.line(surface, (240, 240, 240), (0, y), (self.width, y), 1)

    def draw_shapes(self, surface, shapes):
        """Рисует все фигуры"""
        for shape in shapes:
            shape.draw(surface)

    def highlight_selected(self, surface, shapes, indices, hovered=-1):
        """Подсвечивает выделенные фигуры и фигуру под курсором"""
        # Сначала подсвечиваем фигуру под курсором (если не выделена)
        if hovered >= 0 and hovered < len(shapes) and hovered not in indices:
            shape = shapes[hovered]
            highlight_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

            if isinstance(shape, Ellipse):
                points = shape.get_points()
                if points:
                    pygame.draw.polygon(highlight_surf, (200, 200, 200, 50), points)
                    pygame.draw.polygon(surface, (200, 200, 200), points, 1)
            else:  # Polygon
                points = shape.get_points()
                pygame.draw.polygon(highlight_surf, (200, 200, 200, 50), points)
                pygame.draw.polygon(surface, (200, 200, 200), points, 1)

            surface.blit(highlight_surf, (0, 0))

        # Затем подсвечиваем выделенные
        for i in indices:
            if i >= len(shapes):
                continue

            shape = shapes[i]

            # Создаем полупрозрачную поверхность
            highlight_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

            if isinstance(shape, Ellipse):
                points = shape.get_points()
                if points:
                    pygame.draw.polygon(highlight_surf, SELECTED, points)
                    pygame.draw.polygon(surface, HIGHLIGHT, points, 2)
            else:  # Polygon
                points = shape.get_points()
                pygame.draw.polygon(highlight_surf, SELECTED, points)
                pygame.draw.polygon(surface, HIGHLIGHT, points, 2)

            surface.blit(highlight_surf, (0, 0))

    def draw_preview(self, surface, start_pos, current_pos, app_state):
        """Рисует предпросмотр фигуры"""
        if not start_pos or not current_pos:
            return

        if app_state.current_tool == "ellipse":
            # Для предпросмотра эллипса используем временный эллипс
            x1, y1 = start_pos
            x2, y2 = current_pos

            center_x = (x1 + x2) / 2
            center_y = (y1 + y2) / 2
            radius_x = abs(x2 - x1) / 2
            radius_y = abs(y2 - y1) / 2

            if radius_x > 0 and radius_y > 0:
                # Создаем временные точки для предпросмотра
                points = []
                num_segments = 32
                for i in range(num_segments):
                    t = 2 * math.pi * i / num_segments
                    x = radius_x * math.cos(t)
                    y = radius_y * math.sin(t)
                    points.append((center_x + x, center_y + y))

                if app_state.fill_mode:
                    s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                    pygame.draw.polygon(s, (*app_state.current_color, 100), points)
                    surface.blit(s, (0, 0))
                    # Контур
                    pygame.draw.polygon(surface, app_state.current_color, points, 1)
                else:
                    pygame.draw.polygon(surface, app_state.current_color, points, app_state.thickness)
        else:  # Многоугольник
            cx = (start_pos[0] + current_pos[0]) // 2
            cy = (start_pos[1] + current_pos[1]) // 2
            r = math.sqrt((current_pos[0] - start_pos[0]) ** 2 +
                          (current_pos[1] - start_pos[1]) ** 2) / 2

            points = []
            for i in range(app_state.polygon_sides):
                a = 2 * math.pi * i / app_state.polygon_sides
                points.append((cx + r * math.cos(a), cy + r * math.sin(a)))

            if app_state.fill_mode:
                s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                pygame.draw.polygon(s, (*app_state.current_color, 100), points)
                surface.blit(s, (0, 0))
                # Контур
                pygame.draw.polygon(surface, app_state.current_color, points, 1)
            else:
                pygame.draw.polygon(surface, app_state.current_color, points, app_state.thickness)