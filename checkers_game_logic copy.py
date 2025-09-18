import pygame
import sys


# constants
WIDTH, HEIGHT = 400, 400
LINE_WIDTH = 5
BOARD_ROWS, BOARD_COLS = 8, 8
CELL_SIZE = WIDTH // BOARD_COLS
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 255, 0)
YELLOW = (255, 255, 0)  # strong, clear highlight
clock = pygame.time.Clock()


class Board:  # store the game (logics and data)

    def __init__(self):
        self.squares = dict()
        for i in range(32):
            self.squares[i] = Square(2*(i % 4) + (i % 2), i // 4)
        self.turn = "Player1"

    def reset(self):  # draw board
        self.squares = dict()
        for i in range(32):
            self.squares[i] = Square(2*(i%4) + (i % 2), i // 4)
        self.turn = "Player1"

    def make_move(self, clicks: list) -> None:
        if self.squares[clicks[0]].piece != None:
            p_type = self.squares[clicks[0]].piece
            self.squares[clicks[0]].piece = None
            self.squares[clicks[1]].piece = p_type

    def forced_moves(self) -> list[list]:
        moves_list = list()
        # add every forced move into the list be checking the pieces around player pieces
        if self.turn == "Player1":
            for p in range(48):
                if getattr(self.squares[p].piece, "player", None) == "Player1":
                    if (
                        getattr(self.squares[p + 7].piece, "player", None) == "Player2"
                        and self.squares[p + 14].piece == None
                        and self.squares[p + 14].color == "White"
                        and self.squares[p + 7].piece.king == False
                    ):
                        moves_list.append([p, p + 14])
                    if (
                        getattr(self.squares[p + 9].piece, "player", None) == "Player2"
                        and self.squares[p + 18].piece == None
                        and self.squares[p + 18].color == "White"
                        and self.squares[p + 9].piece.king == False
                    ):
                        moves_list.append([p, p + 18])

        else:
            for p in range(-63, -15):
                if getattr(self.squares[-p].piece, "player", None) == "Player2":
                    if (
                        getattr(self.squares[-(p + 7)].piece, "player", None)
                        == "Player1"
                        and self.squares[-(p + 14)].piece == None
                        and self.squares[-(p + 14)].color == "White"
                        and self.squares[-(p + 7)].piece.king == False
                    ):
                        moves_list.append([-p, -(p + 14)])
                    if (
                        getattr(self.squares[-(p + 9)].piece, "player", None)
                        == "Player1"
                        and self.squares[-(p + 18)].piece == None
                        and self.squares[-(p + 18)].color == "White"
                        and self.squares[-(p + 9)].piece.king == False
                    ):
                        moves_list.append([-p, -(p + 18)])
        return moves_list

    def legal_moves(self) -> list[list]:
        # maybe legal moves should return list of all legal moves
        # that way the function can be reused both on forced_moves and check_winner
        # and there is maybe here i add multiple jump
        move_list = []
        for p in range(32):
            if getattr(self.squares[p].piece, "player", None) == self.turn:
                if self.squares[p + 7].piece == None:  # normal moves
                    move_list.append([p, p + 7])
                elif self.squares[p + 9].piece == None:
                    move_list.append([p + 9])
                else:  # take moves
                    if (self.squares[p + 7].piece.player == ("Player2" if self.turn == "Player1" else "Player1") and self.squares[p + 14].piece == None):    
                        if (self.squares[p].piece.king == False and self.squares[p + 7].piece.king == True):
                            continue
                        else:
                            move_list.append([p, p + 14])
                    elif (self.squares[p + 9].piece.player == ("Player2" if self.turn == "Player1" else "Player1") and self.squares[p + 18].piece == None):
                        if (self.squares[p].piece.king == False and self.squares[p + 7].piece.king == True):
                            continue
                        else:
                            move_list.append([p, p + 18])
        return move_list

    def check_winner(self) -> str:
        player_1_pieces = list()
        player_2_pieces = list()
        for p in range(64):
            if self.squares[p].color == "White" and self.squares[p].piece != None:
                if self.squares[p].piece.player == "Player1":
                    player_1_pieces.append(p)

                elif self.squares[p].piece.player == "Player2":
                    player_2_pieces.append(p)
        if len(player_2_pieces) == 0:  # when there is no lenger pieces left
            return "Player1"
        if len(player_1_pieces) == 0:
            return "Player2"

        # here i need mechanism to find winner where there is no longer any move

        return None


class Square:  # cell on the board
    def __init__(self, row, col):
        self.pos = (row, col)
        self.piece = None
        if 0 <= col <= 2:
                self.piece = Piece("Player1")
        elif 5 <= col <= 7:
                self.piece = Piece("Player2")


class Piece:  # checkers piece itself
    def __init__(self, player):
        self.king = False
        self.player = player


class Game:  # intializing, tracking, event handling and manage turns
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT + 60))
        self.caption = pygame.display.set_caption("DAMA")

        self.font = pygame.font.Font(None, 50)
        self.msg_font = pygame.font.Font(None, 40)

        self.board = Board()
        self.running = True
        self.selected_square = None
        self.target_square = None
        self.clicks = []

    def render_game(self):
        for r in range(8):
            for c in range(8):
                position_x = r * CELL_SIZE
                position_y = c * CELL_SIZE
                rect = pygame.Rect(position_x, position_y, CELL_SIZE, CELL_SIZE)
                if (r + c) % 2 == 0:
                    color = WHITE
                    pygame.draw.rect(self.screen, color, rect)

                else:
                    color = BLACK
                    pygame.draw.rect(self.screen, color, rect)

                if self.selected_square:
                    row, col = self.selected_square
                    rect2 = (row * CELL_SIZE, col * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                    pygame.draw.rect(self.screen, YELLOW, rect2, 10)

                i = c * 8 + r

                text_surface = self.font.render(str(i), True, BLACK)
                text_rect = text_surface.get_rect(topleft=rect.topleft)
                self.screen.blit(text_surface, text_rect)

                if self.board.squares[i].piece != None:
                    center = (position_x + CELL_SIZE / 2, position_y + CELL_SIZE / 2)
                    if self.board.squares[i].piece.player == "Player1":
                        if i in range(56, 64):
                            self.board.squares[i].piece.king = True  # promote to king
                        pygame.draw.circle(self.screen, RED, center, CELL_SIZE / 3)

                    else:
                        if i in range(0, 8):
                            self.board.squares[i].piece.king = True
                        pygame.draw.circle(self.screen, BLUE, center, CELL_SIZE / 3)

                    if self.board.squares[i].piece.king == True:
                        text_surface = self.font.render("K", True, YELLOW)
                        text_rect = text_surface.get_rect(center=center)
                        self.screen.blit(text_surface, text_rect)

    def handle_click(self, x, y):
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            self.selected_square = None
            col, row = y // CELL_SIZE, x // CELL_SIZE
            i = col * 8 + row
            if len(self.clicks) != 0 and self.board.squares[i].piece == None:
                self.clicks.append(i)
                return None
            if self.board.squares[i].piece:
                if self.board.squares[i].piece.player == self.board.turn:
                    self.clicks = []  # make sure clicks start on every new pawn
                    self.clicks.append(i)
                    self.selected_square = (row, col)
                    return None
            self.clicks = []

    def game_status(self):
        if self.board.check_winner() != None:
            msg = (
                "Player 1 Wins"
                if self.board.check_winner() == "Player1"
                else "Player2 Wins"
            )
        else:
            msg = f"{self.board.turn} Turn"
        text = self.msg_font.render(msg, True, BLACK)
        self.screen.blit(text, (WIDTH / 2 - 10, HEIGHT + 10))

    def run(self):
        while self.running:
            self.screen.fill(WHITE)
            self.render_game()
            self.game_status()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    x, y = event.pos
                    self.handle_click(x, y)
                    if len(self.clicks) == 2:
                        force_moves = self.board.forced_moves()
                        print(force_moves)
                        if len(force_moves) != 0:
                            if self.clicks not in force_moves:
                                continue
                            else:
                                self.board.legal_move(self.clicks)
                                self.board.make_move(self.clicks)
                                self.board.turn = (
                                    "Player2"
                                    if self.board.turn == "Player1"
                                    else "Player1"
                                )

                        else:
                            if self.board.legal_move(self.clicks):
                                self.board.make_move(self.clicks)
                                self.board.turn = (
                                    "Player2"
                                    if self.board.turn == "Player1"
                                    else "Player1"
                                )
                        self.selected_square = None
                        self.clicks = []

                elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.render_game()

            pygame.display.flip()


if __name__ == "__main__":
    # Game().run()
    board = Board()
    print(board.legal_moves())
