import pygame
import math

from config import COLORS, COLOR_NAMES
from shapes import Ellipse, Polygon
from transform import Transform


class InputHandler:
    """Обработчик пользовательского ввода"""

    def __init__(self, app_state, canvas, toolbar, canvas_height):
        self.app_state = app_state
        self.canvas = canvas
        self.toolbar = toolbar
        self.canvas_height = canvas_height
        self.keys_pressed = set()

        # Режимы взаимодействия
        self.select_mode = True
        self.hovered_shape = -1

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False

        elif event.type == pygame.KEYDOWN:
            self.keys_pressed.add(event.key)
            self.handle_key_down(event)
            return True

        elif event.type == pygame.KEYUP:
            if event.key in self.keys_pressed:
                self.keys_pressed.remove(event.key)
            if event.key == pygame.K_r:
                self.app_state.rotating = False
            if event.key == pygame.K_LCTRL or event.key == pygame.K_RCTRL:
                self.select_mode = True
            return True

        elif event.type == pygame.MOUSEMOTION:
            self.handle_mouse_motion(event)
            return True

        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.handle_mouse_down(event)
            return True

        elif event.type == pygame.MOUSEBUTTONUP:
            self.handle_mouse_up(event)
            return True

        elif event.type == pygame.MOUSEWHEEL:
            self.handle_mouse_wheel(event)
            return True

        return True

    def handle_key_down(self, event):
        # Переключение режимов
        if event.key == pygame.K_LCTRL or event.key == pygame.K_RCTRL:
            self.select_mode = False

        # Очистка
        elif event.key == pygame.K_c and not (
                pygame.K_LCTRL in self.keys_pressed or pygame.K_RCTRL in self.keys_pressed):
            self.app_state.clear()

        # Сохранение
        elif event.key == pygame.K_s:
            self.app_state.save_png()

        # Переключение заливки
        elif event.key == pygame.K_f:
            self.app_state.fill_mode = not self.app_state.fill_mode

        # Отражение
        elif event.key == pygame.K_x:
            if self.app_state.selected_indices:
                self.app_state.transform_selected(Transform.reflect_x)

        # Поворот
        elif event.key == pygame.K_r:
            if self.app_state.selected_indices:
                self.app_state.rotating = True
                self.app_state.last_mouse_pos = pygame.mouse.get_pos()

        # Выход
        elif event.key == pygame.K_ESCAPE:
            return False

        return True

    def handle_mouse_motion(self, event):
        mouse = pygame.mouse.get_pos()

        # Обновляем hover для интерфейса
        self.toolbar.update_hover(mouse)

        # Если курсор на холсте, проверяем, над какой фигурой он находится
        if mouse[1] < self.canvas_height:
            self.hovered_shape = self.app_state.find_shape_at(mouse)
        else:
            self.hovered_shape = -1

        # Обработка поворота
        if self.app_state.rotating and self.app_state.selected_indices and self.app_state.last_mouse_pos:
            dx = mouse[0] - self.app_state.last_mouse_pos[0]
            if dx != 0:
                angle = dx * 0.01
                self.app_state.transform_selected(Transform.rotate_point, angle)
                self.app_state.last_mouse_pos = mouse

    def handle_mouse_down(self, event):
        mouse = pygame.mouse.get_pos()

        # Проверяем клик по панели инструментов
        if mouse[1] >= self.canvas_height:
            action = self.toolbar.handle_click(mouse)
            if action:
                self.handle_toolbar_action(action)
            return

        # Клик по холсту
        shift_pressed = pygame.K_LSHIFT in self.keys_pressed or pygame.K_RSHIFT in self.keys_pressed

        if event.button == 1:  # Левая кнопка
            if not self.select_mode:  # Режим рисования (Ctrl зажат)
                self.app_state.drawing = True
                self.app_state.start_pos = mouse
                print(f"Рисование {self.app_state.get_tool_name()}")
            else:  # Режим выделения
                idx = self.app_state.find_shape_at(mouse)

                if idx != -1:
                    if shift_pressed:
                        # Добавляем к выделению
                        if idx in self.app_state.selected_indices:
                            self.app_state.selected_indices.remove(idx)
                            print(f"Фигура {idx} удалена из выделения")
                        else:
                            self.app_state.selected_indices.append(idx)
                            print(f"Фигура {idx} добавлена к выделению")
                    else:
                        # Одиночное выделение
                        self.app_state.selected_indices = [idx]
                        print(f"Выделена фигура {idx}")

                    # Показываем центр группы если выделено несколько
                    if len(self.app_state.selected_indices) > 1:
                        center = self.app_state.get_common_center()
                        if center:
                            print(f"Общий центр: ({int(center[0])}, {int(center[1])})")
                else:
                    # Клик по пустому месту - снимаем выделение
                    if not shift_pressed:
                        self.app_state.selected_indices = []
                        print("Выделение снято")

        elif event.button == 3:  # Правая кнопка
            self.app_state.selected_indices = []
            print("Выделение снято")

    def handle_toolbar_action(self, action):
        """Обрабатывает действие от панели инструментов"""
        action_type, value = action

        if action_type == "tool":
            self.app_state.set_tool(value)
            print(f"Инструмент: {value}")

        elif action_type == "thickness":
            self.app_state.thickness = self.app_state.thickness + 1 if self.app_state.thickness < 10 else 1
            print(f"Толщина: {self.app_state.thickness}")

        elif action_type == "sides":
            self.app_state.polygon_sides = self.app_state.polygon_sides + 1 if self.app_state.polygon_sides < 10 else 3
            print(f"Стороны: {self.app_state.polygon_sides}")

        elif action_type == "fill":
            self.app_state.fill_mode = not self.app_state.fill_mode
            print(f"Заливка: {'вкл' if self.app_state.fill_mode else 'выкл'}")

        elif action_type == "save":
            self.app_state.save_png()
            print("Сохранение...")

        elif action_type == "clear":
            self.app_state.clear()
            print("Очистка...")

        elif action_type == "exit":
            pygame.event.post(pygame.event.Event(pygame.QUIT))

        elif action_type == "color":
            self.app_state.current_color = COLORS[value]
            print(f"Цвет: {COLOR_NAMES[value]}")

    def handle_mouse_up(self, event):
        if event.button == 1 and self.app_state.drawing and self.app_state.start_pos:
            end = pygame.mouse.get_pos()

            if self.app_state.current_tool == "ellipse":
                # Вычисляем центр и радиусы для эллипса
                x1, y1 = self.app_state.start_pos
                x2, y2 = end

                center_x = (x1 + x2) / 2
                center_y = (y1 + y2) / 2
                radius_x = abs(x2 - x1) / 2
                radius_y = abs(y2 - y1) / 2

                # Минимальный размер
                if radius_x > 5 and radius_y > 5:
                    shape = Ellipse(center_x, center_y, radius_x, radius_y,
                                    self.app_state.current_color,
                                    self.app_state.thickness,
                                    self.app_state.fill_mode,
                                    0)  # Начальный угол = 0
                    self.app_state.add_shape(shape)
                    print(f"Эллипс добавлен. Всего: {len(self.app_state.shapes)}")

            else:  # Многоугольник
                cx = (self.app_state.start_pos[0] + end[0]) // 2
                cy = (self.app_state.start_pos[1] + end[1]) // 2
                r = math.sqrt((end[0] - self.app_state.start_pos[0]) ** 2 +
                              (end[1] - self.app_state.start_pos[1]) ** 2) / 2
                if r > 10:  # Минимальный радиус
                    shape = Polygon(cx, cy, r, self.app_state.polygon_sides,
                                    self.app_state.current_color,
                                    self.app_state.thickness,
                                    self.app_state.fill_mode)
                    self.app_state.add_shape(shape)
                    print(f"Многоугольник добавлен. Всего: {len(self.app_state.shapes)}")

            self.app_state.drawing = False
            self.app_state.start_pos = None

    def handle_mouse_wheel(self, event):
        if self.app_state.selected_indices:
            # Масштабирование выделенных фигур
            scale = 1.0 + event.y * 0.1
            self.app_state.transform_selected(Transform.scale_point, scale)
            print(f"Масштаб: {'+' if event.y > 0 else '-'}{abs(event.y) * 10}%")
        else:
            # Обычное поведение
            if self.app_state.current_tool == "polygon":
                old = self.app_state.polygon_sides
                self.app_state.polygon_sides = max(3, min(10, self.app_state.polygon_sides + event.y))
                if old != self.app_state.polygon_sides:
                    print(f"Стороны: {self.app_state.polygon_sides}")
            else:
                old = self.app_state.thickness
                self.app_state.thickness = max(1, min(10, self.app_state.thickness + event.y))
                if old != self.app_state.thickness:
                    print(f"Толщина: {self.app_state.thickness}")