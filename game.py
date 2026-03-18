import pygame
from config import WIDTH, HEIGHT, CANVAS_HEIGHT, FPS, WHITE, HIGHLIGHT
from canvas import Canvas
from ui import Toolbar
from app_state import AppState
from input_handler import InputHandler


class Game:
    """Главный класс приложения"""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Рисовалка - Вариант 10")
        self.clock = pygame.time.Clock()

        self.font = pygame.font.Font(None, 20)  # Уменьшенный шрифт
        self.small_font = pygame.font.Font(None, 14)  # Еще меньше для подсказок

        self.app_state = AppState()
        self.canvas = Canvas(WIDTH, CANVAS_HEIGHT)
        self.toolbar = Toolbar(CANVAS_HEIGHT, self.font, self.small_font)
        self.toolbar.set_app_state(self.app_state)

        self.input_handler = InputHandler(self.app_state, self.canvas, self.toolbar, CANVAS_HEIGHT)

        self.running = True

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if not self.input_handler.handle_event(event):
                    self.running = False

            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()

    def draw(self):
        self.screen.fill(WHITE)

        # Сетка
        self.canvas.draw_grid(self.screen)

        # Фигуры
        self.canvas.draw_shapes(self.screen, self.app_state.shapes)

        # Подсветка
        self.canvas.highlight_selected(self.screen, self.app_state.shapes,
                                       self.app_state.selected_indices,
                                       self.input_handler.hovered_shape)

        # Общий центр
        if len(self.app_state.selected_indices) > 1:
            center = self.app_state.get_common_center()
            if center:
                cx, cy = int(center[0]), int(center[1])
                pygame.draw.circle(self.screen, HIGHLIGHT, (cx, cy), 5, 2)
                pygame.draw.line(self.screen, HIGHLIGHT, (cx - 8, cy), (cx + 8, cy), 1)
                pygame.draw.line(self.screen, HIGHLIGHT, (cx, cy - 8), (cx, cy + 8), 1)

        # Предпросмотр
        if self.app_state.drawing and self.app_state.start_pos:
            self.canvas.draw_preview(self.screen, self.app_state.start_pos,
                                     pygame.mouse.get_pos(), self.app_state)

        # Интерфейс
        self.toolbar.update_hover(pygame.mouse.get_pos())
        self.toolbar.update()
        self.toolbar.draw(self.screen)