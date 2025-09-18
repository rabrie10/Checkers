import pygame
import sys

# Constants
WIDTH, HEIGHT = 300, 300
LINE_WIDTH = 5
BOARD_ROWS, BOARD_COLS = 3, 3
CELL_SIZE = WIDTH // BOARD_COLS
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

class Board:
    def __init__(self):
        self.grid = [["." for _ in range(3)] for _ in range(3)]
        self.current_mark = "X"
        self.winner = None

    def reset(self):
        self.grid = [["." for _ in range(3)] for _ in range(3)]
        self.current_mark = "X"
        self.winner = None

    def make_move(self, row, col):
        if self.grid[row][col] == "." and not self.winner:
            self.grid[row][col] = self.current_mark
            self.winner = self.check_winner()
            if not self.winner:
                self.current_mark = "O" if self.current_mark == "X" else "X"

    def check_winner(self):
        lines = []
        for i in range(3):
            lines.append(self.grid[i])  # rows
            lines.append([self.grid[r][i] for r in range(3)])  # cols
        lines.append([self.grid[i][i] for i in range(3)])      # main diag
        lines.append([self.grid[i][2 - i] for i in range(3)])  # anti diag

        for line in lines:
            if line == ["X"] * 3:
                return "X"
            if line == ["O"] * 3:
                return "O"

        if all(cell != "." for row in self.grid for cell in row):
            return "Draw"

        return None


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT + 60))
        pygame.display.set_caption("Tic Tac Toe")

        self.font = pygame.font.Font(None, 100)
        self.msg_font = pygame.font.Font(None, 40)

        self.board = Board()
        self.running = True

    def draw_grid(self):
        for c in range(1, BOARD_COLS):
            pygame.draw.line(self.screen, BLACK, (c * CELL_SIZE, 0), (c * CELL_SIZE, HEIGHT), LINE_WIDTH)
        for r in range(1, BOARD_ROWS):
            pygame.draw.line(self.screen, BLACK, (0, r * CELL_SIZE), (WIDTH, r * CELL_SIZE), LINE_WIDTH)

    def draw_marks(self):
        for r in range(3):
            for c in range(3):
                mark = self.board.grid[r][c]
                if mark != ".":
                    text = self.font.render(mark, True, BLACK)
                    self.screen.blit(text, (c * CELL_SIZE + 30, r * CELL_SIZE + 10))

    def draw_status(self):
        if self.board.winner:
            msg = "Draw!" if self.board.winner == "Draw" else f"{self.board.winner} wins!"
        else:
            msg = f"Turn: {self.board.current_mark}"
        text = self.msg_font.render(msg, True, BLACK)
        self.screen.blit(text, (10, HEIGHT + 10))

    def handle_click(self, x, y):
        if y < HEIGHT and not self.board.winner:  # only board area
            row, col = y // CELL_SIZE, x // CELL_SIZE
            self.board.make_move(row, col)

    def run(self):
        while self.running:
            self.screen.fill(WHITE)
            self.draw_grid()
            self.draw_marks()
            self.draw_status()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    x, y = event.pos
                    self.handle_click(x, y)
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.board.reset()

            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
