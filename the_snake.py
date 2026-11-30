"""Игра «Изгиб Питона» (классическая «Змейка» на Pygame)."""

from random import choice, randint

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета игровых элементов:
BOARD_BACKGROUND_COLOR = (15, 15, 20)
GRID_COLOR = (28, 28, 36)
BORDER_COLOR = (40, 40, 50)
APPLE_COLOR = (235, 64, 52)
SNAKE_COLOR = (46, 204, 113)
SNAKE_HEAD_COLOR = (39, 174, 96)

# Скорость движения змейки:
SPEED = 10

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


def draw_grid():
    """Отрисовывает тонкую сетку на игровом поле."""
    for x in range(0, SCREEN_WIDTH, GRID_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, SCREEN_HEIGHT))
    for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (0, y), (SCREEN_WIDTH, y))


class GameObject:
    """Базовый класс для всех игровых объектов."""

    def __init__(self, body_color=None):
        """Инициализирует позицию по центру экрана и цвет объекта."""
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = body_color

    def draw(self):
        """Абстрактный метод для отрисовки объекта на экране."""
        pass


class Apple(GameObject):
    """Класс, описывающий яблоко и его поведение на игровом поле."""

    def __init__(self, occupied_positions=None, body_color=APPLE_COLOR):
        """Инициализирует яблоко и задаёт его случайную позицию."""
        super().__init__(body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=None):
        """Устанавливает случайное положение яблока в пределах сетки."""
        if occupied_positions is None:
            occupied_positions = []
        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if self.position not in occupied_positions:
                break

    def draw(self):
        """Отрисовывает яблоко на игровой поверхности."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect, border_radius=5)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1, border_radius=5)


class Snake(GameObject):
    """Класс, описывающий змейку и её поведение на игровом поле."""

    def __init__(self, body_color=SNAKE_COLOR):
        """Инициализирует начальное состояние змейки."""
        super().__init__(body_color)
        self.reset()
        self.direction = RIGHT

    def update_direction(self):
        """Обновляет направление движения змейки после нажатия клавиши."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Обновляет позиции сегментов змейки с учётом прохода сквозь стены."""
        head_x, head_y = self.get_head_position()
        dir_x, dir_y = self.direction
        new_head = (
            (head_x + dir_x * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dir_y * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def draw(self):
        """Отрисовывает змейку на экране."""
        for position in self.positions[1:]:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect, border_radius=4)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1, border_radius=4)

        head_rect = pygame.Rect(
            self.get_head_position(), (GRID_SIZE, GRID_SIZE)
        )
        pygame.draw.rect(
            screen, SNAKE_HEAD_COLOR, head_rect, border_radius=5
        )
        pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1, border_radius=5)

    def get_head_position(self):
        """Возвращает текущие координаты головы змейки."""
        return self.positions[0]

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш для управления направлением змейки."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                raise SystemExit
            elif event.key == pygame.K_SPACE:
                return 'pause'
            elif (
                event.key in (pygame.K_UP, pygame.K_w)
                and game_object.direction != DOWN
            ):
                game_object.next_direction = UP
            elif (
                event.key in (pygame.K_DOWN, pygame.K_s)
                and game_object.direction != UP
            ):
                game_object.next_direction = DOWN
            elif (
                event.key in (pygame.K_LEFT, pygame.K_a)
                and game_object.direction != RIGHT
            ):
                game_object.next_direction = LEFT
            elif (
                event.key in (pygame.K_RIGHT, pygame.K_d)
                and game_object.direction != LEFT
            ):
                game_object.next_direction = RIGHT
    return None


def main():
    """Запускает основной игровой цикл."""
    pygame.init()
    snake = Snake()
    apple = Apple(snake.positions)
    best_score = 1
    paused = False

    while True:
        clock.tick(SPEED)
        action = handle_keys(snake)
        if action == 'pause':
            paused = not paused

        if not paused:
            snake.update_direction()
            snake.move()

            if snake.get_head_position() == apple.position:
                snake.length += 1
                best_score = max(best_score, snake.length)
                apple.randomize_position(snake.positions)
            elif snake.get_head_position() in snake.positions[1:]:
                snake.reset()
                apple.randomize_position(snake.positions)

        status = ' | ПАУЗА' if paused else ''
        pygame.display.set_caption(
            f'Змейка | Счёт: {snake.length} | Рекорд: {best_score}{status}'
        )

        screen.fill(BOARD_BACKGROUND_COLOR)
        draw_grid()
        apple.draw()
        snake.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
