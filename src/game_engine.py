from .pieces import General


class GameEngine:
    def __init__(self, board):
        self.board = board

    def validate_move(self, from_pos, to_pos):
        piece = self.board.get_piece(from_pos)
        if piece is None:
            return False
        if not piece.is_valid_move(self.board, from_pos, to_pos):
            return False
        # Simulate the move and check Flying General rule
        if self._causes_flying_general(from_pos, to_pos):
            return False
        return True

    def _causes_flying_general(self, from_pos, to_pos):
        """Check if a move would cause the two Generals to face each other."""
        # Simulate move
        piece = self.board.get_piece(from_pos)
        captured = self.board.get_piece(to_pos)
        self.board.remove_piece(from_pos)
        old_pos = piece.position
        piece.position = to_pos
        self.board.place_piece(piece)

        result = self._generals_facing()

        # Undo move
        self.board.remove_piece(to_pos)
        piece.position = old_pos
        self.board.place_piece(piece)
        if captured:
            self.board.place_piece(captured)

        return result

    def _generals_facing(self):
        """Check if both Generals are on the same column with nothing between."""
        generals = [p for p in self.board.get_all_pieces() if isinstance(p, General)]
        if len(generals) != 2:
            return False
        g1, g2 = generals
        r1, c1 = g1.position
        r2, c2 = g2.position
        if c1 != c2:
            return False
        min_r, max_r = min(r1, r2), max(r1, r2)
        for r in range(min_r + 1, max_r):
            if self.board.get_piece((r, c1)) is not None:
                return False
        return True

    def make_move(self, from_pos, to_pos):
        """Execute a move and return result dict with 'legal', 'win' keys."""
        if not self.validate_move(from_pos, to_pos):
            return {'legal': False, 'win': False}

        target = self.board.get_piece(to_pos)
        win = isinstance(target, General)

        piece = self.board.get_piece(from_pos)
        self.board.remove_piece(from_pos)
        piece.position = to_pos
        self.board.place_piece(piece)

        return {'legal': True, 'win': win}
