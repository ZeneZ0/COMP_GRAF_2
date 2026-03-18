import pygame

# Инициализация Pygame (только для констант цветов)
pygame.init()

# Размеры окна
WIDTH, HEIGHT = 1000, 700
CANVAS_HEIGHT = HEIGHT - 100
FPS = 60

# Основные цвета интерфейса
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
DARK = (60, 60, 60)
SELECTED = (255, 255, 0, 100)  # С прозрачностью
HIGHLIGHT = (255, 255, 0)

# Цвета для рисования
BLUE = (0, 0, 255)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
GREEN = (0, 255, 0)
PURPLE = (128, 0, 128)

COLORS = [BLUE, RED, YELLOW, GREEN, PURPLE]
COLOR_NAMES = ["Синий", "Красный", "Желтый", "Зеленый", "Фиолетовый"]