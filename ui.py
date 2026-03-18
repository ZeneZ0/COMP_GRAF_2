import pygame
from config import WIDTH, DARK, WHITE, COLORS


class Button:
    """Класс кнопки интерфейса"""

    def __init__(self, x, y, width, height, text, color, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.action = action
        self.active = False
        self.hover = False

    def draw(self, surface, font):
        # Определяем цвет кнопки
        if self.active:
            color = (min(self.color[0] + 70, 255),
                     min(self.color[1] + 70, 255),
                     min(self.color[2] + 70, 255))
        elif self.hover:
            color = (min(self.color[0] + 40, 255),
                     min(self.color[1] + 40, 255),
                     min(self.color[2] + 40, 255))
        else:
            color = self.color

        # Рисуем кнопку с закругленными углами
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=5)

        # Текст
        text_surf = font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def update_hover(self, pos):
        self.hover = self.rect.collidepoint(pos)

    def handle_click(self, pos):
        return self.rect.collidepoint(pos)


class ColorButton:
    """Кнопка выбора цвета"""

    def __init__(self, x, y, size, color, color_index):
        self.rect = pygame.Rect(x, y, size, size)
        self.color = color
        self.color_index = color_index
        self.selected = False
        self.hover = False

    def draw(self, surface):
        # Рисуем цветной квадрат
        pygame.draw.rect(surface, self.color, self.rect, border_radius=3)

        # Рамка при наведении или выделении
        if self.selected:
            pygame.draw.rect(surface, WHITE, self.rect, 3, border_radius=3)
        elif self.hover:
            pygame.draw.rect(surface, (200, 200, 200), self.rect, 2, border_radius=3)

    def update_hover(self, pos):
        self.hover = self.rect.collidepoint(pos)

    def contains(self, pos):
        return self.rect.collidepoint(pos)


class Toolbar:
    """Панель инструментов"""

    def __init__(self, y_position, font, small_font):
        self.y = y_position
        self.font = font
        self.small_font = small_font
        self.buttons = []
        self.color_buttons = []
        self.app_state = None

        self.create_buttons()

    def set_app_state(self, app_state):
        """Устанавливает ссылку на состояние приложения"""
        self.app_state = app_state

    def create_buttons(self):
        y = self.y + 10

        # Кнопки инструментов (слева)
        self.ellipse_btn = Button(10, y, 70, 35, "Эллипс", (52, 152, 219))
        self.polygon_btn = Button(90, y, 110, 35, "Многоуг", (155, 89, 182))
        self.buttons.extend([self.ellipse_btn, self.polygon_btn])

        # Кнопки параметров
        self.thickness_btn = Button(210, y, 70, 35, f"Т:{3}", (46, 204, 113))
        self.sides_btn = Button(290, y, 70, 35, f"С:{5}", (241, 196, 15))
        self.fill_btn = Button(370, y, 70, 35, "Залив", (231, 76, 76))
        self.buttons.extend([self.thickness_btn, self.sides_btn, self.fill_btn])

        # Цвета (компактно)
        for i, color in enumerate(COLORS):
            x = 460 + i * 35
            self.color_buttons.append(ColorButton(x, y, 30, color, i))

        # Кнопки действий (справа)
        self.save_btn = Button(670, y, 70, 35, "Save", (39, 174, 96))
        self.clear_btn = Button(750, y, 70, 35, "Clear", (192, 57, 43))
        self.exit_btn = Button(830, y, 60, 35, "Выход", (100, 100, 100))
        self.buttons.extend([self.save_btn, self.clear_btn, self.exit_btn])

        # Информационная кнопка Ctrl
        self.ctrl_btn = Button(900, y, 50, 35, "Ctrl", (80, 80, 80))
        self.ctrl_btn.active = False
        self.buttons.append(self.ctrl_btn)

    def update_hover(self, mouse_pos):
        """Обновляет состояние наведения для всех кнопок"""
        for btn in self.buttons:
            btn.update_hover(mouse_pos)
        for btn in self.color_buttons:
            btn.update_hover(mouse_pos)

    def update(self):
        """Обновляет текст кнопок в соответствии с состоянием"""
        if not self.app_state:
            return

        self.ellipse_btn.active = (self.app_state.current_tool == "ellipse")
        self.polygon_btn.active = (self.app_state.current_tool == "polygon")

        self.thickness_btn.text = f"Т:{self.app_state.thickness}"
        self.sides_btn.text = f"С:{self.app_state.polygon_sides}"

        # Меняем цвет кнопки заливки
        if self.app_state.fill_mode:
            self.fill_btn.color = (46, 204, 113)
            self.fill_btn.text = "Залив✓"
        else:
            self.fill_btn.color = (231, 76, 76)
            self.fill_btn.text = "Залив✗"

        # Обновляем выделение цветов
        for btn in self.color_buttons:
            btn.selected = (COLORS[btn.color_index] == self.app_state.current_color)

    def draw(self, surface):
        if not self.app_state:
            return

        # Фон панели
        pygame.draw.rect(surface, (44, 62, 80), (0, self.y, WIDTH, 100))
        pygame.draw.line(surface, (52, 73, 94), (0, self.y), (WIDTH, self.y), 2)

        # Кнопки
        for btn in self.buttons:
            btn.draw(surface, self.font)

        # Цвета
        for btn in self.color_buttons:
            btn.draw(surface)

        # СТАТУС (слева, одна строка)
        status = f"📊 {self.app_state.get_shape_count()} | ✨ {self.app_state.get_selected_count()} | 🛠️ {self.app_state.get_tool_name()}"
        text = self.small_font.render(status, True, (200, 200, 200))
        surface.blit(text, (10, self.y + 55))

        # ПОДСКАЗКИ ПО УПРАВЛЕНИЮ (компактно, в две строки)
        # Первая строка - выделение и рисование
        hints1 = "🖱️ЛКМ-выбрать  Shift+ЛКМ-+/−  Ctrl+ЛКМ-рисовать  ПКМ-снять"
        text1 = self.small_font.render(hints1, True, (200, 200, 150))
        surface.blit(text1, (WIDTH - 600, self.y + 45))

        # Вторая строка - трансформации
        hints2 = "🔄R+↔️-поворот  🔍Колесо-масштаб  ↔️X-отражение"
        text2 = self.small_font.render(hints2, True, (255, 200, 100))
        surface.blit(text2, (WIDTH - 500, self.y + 70))

    def handle_click(self, pos):
        """Обрабатывает клик по панели инструментов - ВОЗВРАЩАЕТ ДЕЙСТВИЕ"""
        if not self.app_state:
            return None

        # Проверяем все кнопки по порядку
        if self.ellipse_btn.handle_click(pos):
            return ("tool", "ellipse")

        elif self.polygon_btn.handle_click(pos):
            return ("tool", "polygon")

        elif self.thickness_btn.handle_click(pos):
            return ("thickness", None)

        elif self.sides_btn.handle_click(pos):
            return ("sides", None)

        elif self.fill_btn.handle_click(pos):
            return ("fill", None)

        elif self.save_btn.handle_click(pos):
            return ("save", None)

        elif self.clear_btn.handle_click(pos):
            return ("clear", None)

        elif self.exit_btn.handle_click(pos):
            return ("exit", None)

        # Проверяем цвета
        for btn in self.color_buttons:
            if btn.contains(pos):
                return ("color", btn.color_index)

        return None