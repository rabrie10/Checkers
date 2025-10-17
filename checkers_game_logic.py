import pygame



#constants
WIDTH, HEIGHT = 600, 600
LINE_WIDTH = 5
BOARD_ROWS, BOARD_COLS = 8, 8
CELL_SIZE = WIDTH // BOARD_COLS
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BROWN = (139, 69, 19)
GREY = (128, 128, 128)
BLUE = (0, 255, 0)
YELLOW = (255, 255, 0)    # strong, clear highlight
clock = pygame.time.Clock()


class Board():# store the game (logics and data)

    def __init__(self):
        self.squares = dict()
        for i in range(64):
            self.squares[i] = Square(i % 8, i // 8)
        self.turn = "Player1"

        

    def reset(self):#draw board
        self.squares = dict()
        for i in range(64):
            self.squares[i] = Square(i % 8, i // 8)

    
    def make_move(self, clicks: list) -> None:
        start, end = clicks
        if abs(start-end) > 9:
            # For capture moves, find the specific chain and remove captured pieces
            capture_moves, _ = self.legal_moves()
            taken_pieces = []
            
            # Find the matching capture chain (including partial chains)
            for chain in capture_moves:
                if chain == clicks:
                    # Exact match - remove pieces for this specific chain
                    for i in range(len(chain) - 1):
                        taken_pieces.append((chain[i] + chain[i+1]) // 2)
                    break
                elif len(chain) > 2 and chain[0] == start and chain[-1] == end:
                    # Full chain match - remove all pieces in the full chain
                    for i in range(len(chain) - 1):
                        taken_pieces.append((chain[i] + chain[i+1]) // 2)
                    break
            
            # Remove all captured pieces
            for taken in taken_pieces:
                self.squares[taken].piece = None
            
        
        moving_piece = self.squares[start].piece
        self.squares[start].piece = None
        self.squares[end].piece = moving_piece

        #promote to king if reached the end
        if moving_piece and not moving_piece.king:
            if self.turn == "Player1" and end >= 56:
                moving_piece.king = True
            elif self.turn == "Player2" and end <= 7:
                moving_piece.king = True
            


    
    def forced_moves(self, capture_moves: list[list]) -> list[list]:
        # A king is not forced to take a normal piece, but is forced to take another king.
        # A normal piece is always forced to capture if possible.
        forced_moves = []
        for m in capture_moves:
            piece = self.squares[m[0]].piece
            if not piece:
                continue
            if not piece.king:
                # Normal piece: always forced to capture
                forced_moves.append(m)
            else:
                # King: only forced if capturing another king
                # Find the captured piece in the move
                for i in range(len(m) - 1):
                    captured_idx = (m[i] + m[i+1]) // 2
                    captured_piece = self.squares[captured_idx].piece
                    if captured_piece and captured_piece.king:
                        forced_moves.append(m)
                        break
        return forced_moves if forced_moves else []
        
                   
    def legal_moves(self) -> tuple[list[list], list[list]]:
        # Returns all possible capture chains (multi-jump and single-jump) and normal moves
        capture_moves, normal_moves = [], []

        def col(idx: int) -> int:
            return idx % 8

        def valid_step(from_idx: int, step: int) -> bool:
            to_idx = from_idx + step
            if not (0 <= to_idx < 64):
                return False
            return abs(col(to_idx) - col(from_idx)) == 1

        def valid_jump(from_idx: int, step: int):
            mid = from_idx + step
            land = from_idx + 2 * step
            if not (0 <= mid < 64 and 0 <= land < 64):
                return False, mid, land
            if abs(col(land) - col(from_idx)) != 2:
                return False, mid, land
            return True, mid, land

        def explore_capture_chains(start_idx: int, piece):
            # Returns all possible capture chains starting from start_idx
            # Including partial chains (1 capture, 2 captures, etc.)
            directions = [-9, -7, 7, 9] if piece.king else ([7, 9] if piece.player == "Player1" else [-7, -9])
            results = []

            def dfs(current_idx: int, captured: set[int], path: list[int]):
                # Add this partial path as a valid move (if it has at least one capture)
                if len(path) > 1:
                    results.append(path.copy())
                
                # Try to extend the chain
                for step in directions:
                    ok, mid, land = valid_jump(current_idx, step)
                    if not ok:
                        continue
                    mid_piece = self.squares[mid].piece
                    if (piece.king == False and mid_piece is not None and mid_piece.player != piece.player and mid_piece.king == False and mid not in captured and
                        self.squares[land].piece is None and self.squares[land].color == "White"):
                        dfs(land, captured | {mid}, path + [land])
                    elif (piece.king == True and mid_piece is not None and mid_piece.player != piece.player  and mid not in captured and
                        self.squares[land].piece is None and self.squares[land].color == "White"):
                        dfs(land, captured | {mid}, path + [land])

            dfs(start_idx, set(), [start_idx])
            return results

        for p in range(64):
            piece = self.squares[p].piece
            if piece is None or piece.player != self.turn:
                continue

            capture_chains = explore_capture_chains(p, piece)
            for chain in capture_chains:
                # Only add chains that actually perform at least one capture (length > 1)
                capture_moves.append(chain)

            if not capture_chains:
                directions = [-9, -7, 7, 9] if piece.king else ([7, 9] if self.turn == "Player1" else [-7, -9])
                for step in directions:
                    if not valid_step(p, step):
                        continue
                    to = p + step
                    if self.squares[to].color == "White" and self.squares[to].piece is None:
                        normal_moves.append([p, to])

        return capture_moves, normal_moves

    
    
  
        
    
                       
        
        

        

    def check_winner(self, capture_moves: list, normal_moves: list) -> str:
        if len(capture_moves) == 0 and len(normal_moves) == 0:
             return ("Player2" if self.turn == "Player1" else "Player1")
        
        
        #here i need mechanism to find winner where there is no longer any move

        return None

        
class Square():# cell on the board
    def __init__(self, row, col):
        self.pos = (row, col)
        self.color = "Black"
        self.piece = None
        if (row + col) % 2 == 0:
            self.color = "White"
        if self.color == "White":
            if 0 <= col <= 2:
                self.piece = Piece("Player1")
            elif 5 <= col <= 7:
                self.piece = Piece("Player2")



class Piece(): # checkers piece itself
    def __init__(self, player):
        self.king = False
        self.player = player

class Game(): # intializing, tracking, event handling and manage turns
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT + 60))
        self.caption = pygame.display.set_caption("DAMA")

        self.font = pygame.font.Font(None, 50)
        self.msg_font = pygame.font.Font(None, 40)

        self.board = Board()
        self.running = True
        self.selected_square = None
        self.moves = [None]
        self.clicks = []
       
    def render_game(self):
        for r in range(8):
            for c in range(8):
                position_x = r*CELL_SIZE
                position_y = c*CELL_SIZE
                rect = pygame.Rect(position_x, position_y, CELL_SIZE, CELL_SIZE)
                if (r + c) % 2 == 0:
                    color = WHITE  
                    pygame.draw.rect(self.screen, color, rect)
                    
                else:
                    color = BLACK
                    pygame.draw.rect(self.screen, color, rect)
                
                if self.selected_square:
                    row, col = self.selected_square
                    rect2 = (row*CELL_SIZE, col*CELL_SIZE, CELL_SIZE, CELL_SIZE)
                    pygame.draw.rect(self.screen, YELLOW, rect2, 10)
                
                i= c*8 + r
                
                
                
                if self.board.squares[i].piece != None:
                        center = (position_x+CELL_SIZE/2, position_y+CELL_SIZE/2)
                        if self.board.squares[i].piece.player == "Player1":
                            pygame.draw.circle(self.screen, BROWN,center, CELL_SIZE/3)
                        
                        else:
                            pygame.draw.circle(self.screen, GREY,center , CELL_SIZE/3)

                        if self.board.squares[i].piece.king == True:
                                text_surface = self.font.render("K", True, YELLOW)
                                text_rect = text_surface.get_rect(center=center)
                                self.screen.blit(text_surface, text_rect)

    
    def handle_click(self, x, y):
            if 0 <= x < WIDTH and 0 <= y < HEIGHT:
                self.selected_square = None
                col, row = y // CELL_SIZE, x // CELL_SIZE
                i = col*8 + row
                if len(self.clicks) != 0 and self.board.squares[i].piece == None:
                    self.clicks.append(i)
                    return None
                if self.board.squares[i].piece:
                    if self.board.squares[i].piece.player == self.board.turn:
                            self.clicks = [] # make sure clicks start on every new pawn
                            self.clicks.append(i)
                            self.selected_square = (row, col)
                            return None
                self.clicks = []

    def game_status(self, capture_moves: list, normal_moves: list):
        winner = self.board.check_winner(capture_moves, normal_moves)
        if winner != None:
            msg = "Player 1 Wins" if winner == "Player1" else "Player2 Wins"
            # Draw "Play Again" button
            button_rect = pygame.Rect(WIDTH//2 - 60, HEIGHT + 30, 120, 30)
            pygame.draw.rect(self.screen, YELLOW, button_rect)
            pygame.draw.rect(self.screen, BLACK, button_rect, 2)
            button_text = self.msg_font.render("Play Again", True, BLACK)
            button_text_rect = button_text.get_rect(center=button_rect.center)
            self.screen.blit(button_text, button_text_rect)
        else:
            msg = f"{self.board.turn} Turn"
        
        text = self.msg_font.render(msg, True, BLACK)
        self.screen.blit(text, (WIDTH/2 - 10, HEIGHT + 10))
                
                




    def run(self):
        # Main game loop
        while self.running:
            self.screen.fill(WHITE)
            self.render_game()
            capture_moves, normal_moves = self.board.legal_moves()
            # print(capture_moves, normal_moves)  # You can uncomment for debugging
            self.game_status(capture_moves, normal_moves)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    x, y = event.pos
                    
                    # Check if game is over and "Play Again" button is clicked
                    winner = self.board.check_winner(capture_moves, normal_moves)
                    if winner != None:
                        button_rect = pygame.Rect(WIDTH//2 - 60, HEIGHT + 30, 120, 30)
                        if button_rect.collidepoint(x, y):
                            # Reset the game
                            self.board.reset()
                            self.selected_square = None
                            self.clicks = []
                            continue
                    
                    # Handle normal game clicks
                    self.handle_click(x, y)
                    if len(self.clicks) == 2:
                        print(capture_moves)
                        force_moves = self.board.forced_moves(capture_moves)
                        # If there are forced moves, only allow those
                        if force_moves:
                            # Check if the move matches any forced capture chain (including partial chains)
                            valid_move = False
                            for chain in force_moves:
                                if self.clicks == chain:
                                    valid_move = True
                                    break
                                elif len(chain) > 2 and self.clicks == [chain[0], chain[-1]]:
                                    valid_move = True
                                    break
                            
                            if not valid_move:
                                # Invalid move, must take forced move
                                self.selected_square = None
                                self.clicks = []
                                continue
                            else:
                                self.board.make_move(self.clicks)
                                self.board.turn = "Player2" if self.board.turn == "Player1" else "Player1"
                        else:
                            # No forced moves, allow any legal move
                            valid_move = False
                            # Check simple moves
                            if self.clicks in normal_moves:
                                valid_move = True
                            # Check capture chains (including partial chains)
                            for chain in capture_moves:
                                if self.clicks == chain:
                                    valid_move = True
                                    break
                                elif len(chain) > 2 and self.clicks == [chain[0], chain[-1]]:
                                    valid_move = True
                                    break
                            
                            if valid_move:
                                self.board.make_move(self.clicks)
                                self.board.turn = "Player2" if self.board.turn == "Player1" else "Player1"
                        self.selected_square = None
                        self.clicks = []

                elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.board.reset()
                    self.selected_square = None
                    self.clicks = []

            pygame.display.flip()


    

if __name__ == "__main__":
    Game().run()

