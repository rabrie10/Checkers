from typing import List, Optional

class Piece:
    def __init__(self, player: str):
        self.player = player
        self.king = False
    
    def to_dict(self) -> dict:
        return {
            "player": self.player,
            "king": self.king
        }


class Square:
    def __init__(self, row: int, col: int):
        self.pos = (row, col)
        self.color = "Black" if (row + col) % 2 == 0 else "White"
        self.piece: Optional[Piece] = None
        if self.color == "White":
            if 0 <= col <= 2:
                self.piece = Piece("Player1") # Player1 is the first player
            elif 5 <= col <= 7:
                self.piece = Piece("Player2") # Player2 is the second player
           

class Board:
    def __init__(self):
        self.squares = {i: Square(i % 8, i // 8) for i in range(64)}
        self.turn = "Player1"

    def reset(self):
        self.__init__()

    def serialize_board(self) -> List[dict]: 
        ''' Return the board as Json friendly format '''
        board_data = []
        for idx, square in self.squares.items():
            board_data.append({
                "idx": idx,
                "color": square.color,
                "piece": None if square.piece is None else {
                    "player": square.piece.player,
                    "king": square.piece.king
                }
            })
        return board_data
    
    def make_move(self, clicks: List[int]) -> dict:
        start, end = clicks
        moving_piece = self.squares[start].piece

        if not moving_piece:
            raise ValueError("No piece to move")
        
        #handle capture move
        if abs(start-end) > 9:
            capture_moves, _ = self.legal_moves()
            taken_pieces = []

            for chain in capture_moves:
                if chain == clicks:
                    for i in range(len(chain) - 1):
                        taken_pieces.append((chain[i] + chain[i+1]) // 2)
                    break
                elif len(chain) > 2 and chain[0] == start and chain[-1] == end:
                    for i in range(len(chain) - 1):
                        taken_pieces.append((chain[i] + chain[i+1]) // 2)
                    break
            
            for taken in taken_pieces:
                self.squares[taken].piece = None
        #move piece
        self.squares[start].piece = None
        self.squares[end].piece = moving_piece

        #promote to king if reached the end
        if moving_piece and not moving_piece.king:
            if self.turn == "Player1" and end >= 56:
                moving_piece.king = True
            elif self.turn == "Player2" and end <= 7:
                moving_piece.king = True
        
        # update turn
        self.turn = "Player2" if self.turn == "Player1" else "Player1"

        return {
            "board": self.serialize_board(),
            "turn": self.turn
        }

    def legal_moves(self) -> tuple[List[List[int]], List[List[int]]]:
        ''' Return all possible capture chains (multi-jump and single-jump) and normal moves '''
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

        def explore_capture_chains(start_idx: int, piece: Piece):
            ''' Returns all possible capture chains starting from start_idx '''
            results = []
            directions = [-9, -7, 7, 9] if piece.king else ([7, 9] if piece.player == "Player1" else [-7, -9])
            
            def dfs(current_idx: int, captured: set[int], path: list[int]):
                ''' Depth-first search for capture chains '''
                if len(path) > 1:
                    results.append(path.copy())
                for step in directions:
                    ok, mid, land = valid_jump(current_idx, step)
                    if not ok:
                        continue
                    mid_piece = self.squares[mid].piece
                    # Custom rule: Regular pieces cannot capture kings
                    if mid_piece is not None and mid_piece.player != piece.player and mid not in captured and self.squares[land].piece is None and self.squares[land].color == "White":
                        # If current piece is NOT a king and target piece IS a king, skip this capture
                        if not piece.king and mid_piece.king:
                            continue
                        dfs(land, captured | {mid}, path + [land])
            dfs(start_idx, set(), [start_idx])
            return results
        
        for p in range(64):
            piece = self.squares[p].piece
            if piece is None or piece.player != self.turn:
                continue
            capture_chains = explore_capture_chains(p, piece)
            capture_moves.extend(capture_chains)
            if not capture_chains:
                directions = [-9, -7, 7, 9] if piece.king else ([7, 9] if self.turn == "Player1" else [-7, -9])
                for step in directions:
                    if not valid_step(p, step):
                        continue
                    to = p + step
                    if self.squares[to].color == "White" and self.squares[to].piece is None:
                        normal_moves.append([p, to])
        return capture_moves, normal_moves
    
    def forced_moves(self, capture_moves: List[List[int]]) -> List[List[int]]:
        forced_moves = []
        for move in capture_moves:
            start_piece = self.squares[move[0]].piece
            if not start_piece:
                continue
            
            # Check what pieces are being captured in this move chain
            captured_pieces = []
            for i in range(len(move) - 1):
                from_idx = move[i]
                to_idx = move[i + 1]
                # Calculate the captured piece position (middle of jump)
                captured_idx = (from_idx + to_idx) // 2
                captured_piece = self.squares[captured_idx].piece
                if captured_piece:
                    captured_pieces.append(captured_piece)
            
            # Custom rule: 
            # - Regular pieces must make ALL available captures
            # - Kings are only forced to capture other kings, not regular pieces
            if not start_piece.king:
                # Regular pieces must make all captures
                forced_moves.append(move)
            else:
                # Kings are only forced to capture if they're capturing another king
                captures_king = any(captured.king for captured in captured_pieces)
                if captures_king:
                    forced_moves.append(move)
        
        return forced_moves if forced_moves else []
    
    def check_result(self) -> Optional[str]:
        
        capture_moves, normal_moves = self.legal_moves()
        if not capture_moves and not normal_moves:
            return "Player2" if self.turn == "Player1" else "Player1"

        pieces = [square.piece for square in self.squares.values() if square.piece]
        players = {piece.player for piece in pieces}
        if len(players) == 1:
            return list(players)[0]
        
        if len(pieces) <= 2:
            return "Draw"
        
        return None
