def _is_path_clear(board, from_pos, to_pos):
    """Check that no pieces exist between from_pos and to_pos (exclusive)."""
    fr, fc = from_pos
    tr, tc = to_pos
    dr = 0 if tr == fr else (1 if tr > fr else -1)
    dc = 0 if tc == fc else (1 if tc > fc else -1)
    r, c = fr + dr, fc + dc
    while (r, c) != (tr, tc):
        if board.get_piece((r, c)) is not None:
            return False
        r += dr
        c += dc
    return True


def _count_pieces_between(board, from_pos, to_pos):
    """Count pieces between from_pos and to_pos (exclusive)."""
    fr, fc = from_pos
    tr, tc = to_pos
    dr = 0 if tr == fr else (1 if tr > fr else -1)
    dc = 0 if tc == fc else (1 if tc > fc else -1)
    count = 0
    r, c = fr + dr, fc + dc
    while (r, c) != (tr, tc):
        if board.get_piece((r, c)) is not None:
            count += 1
        r += dr
        c += dc
    return count


class Piece:
    def __init__(self, color, position):
        self.color = color
        self.position = position

    def is_valid_move(self, board, from_pos, to_pos):
        raise NotImplementedError


class General(Piece):
    # Red palace: rows 1-3, cols 4-6
    # Black palace: rows 8-10, cols 4-6
    RED_PALACE = {(r, c) for r in range(1, 4) for c in range(4, 7)}
    BLACK_PALACE = {(r, c) for r in range(8, 11) for c in range(4, 7)}

    def is_valid_move(self, board, from_pos, to_pos):
        fr, fc = from_pos
        tr, tc = to_pos
        # Must move exactly one step horizontally or vertically
        if abs(fr - tr) + abs(fc - tc) != 1:
            return False
        # Must stay within palace
        palace = self.RED_PALACE if self.color == 'Red' else self.BLACK_PALACE
        if to_pos not in palace:
            return False
        return True


class Guard(Piece):
    RED_PALACE = General.RED_PALACE
    BLACK_PALACE = General.BLACK_PALACE

    def is_valid_move(self, board, from_pos, to_pos):
        fr, fc = from_pos
        tr, tc = to_pos
        # Must move exactly one step diagonally
        if abs(fr - tr) != 1 or abs(fc - tc) != 1:
            return False
        # Must stay within palace
        palace = self.RED_PALACE if self.color == 'Red' else self.BLACK_PALACE
        if to_pos not in palace:
            return False
        return True


class Rook(Piece):
    def is_valid_move(self, board, from_pos, to_pos):
        fr, fc = from_pos
        tr, tc = to_pos
        # Must move along a rank or file
        if fr != tr and fc != tc:
            return False
        # Path must be clear
        return _is_path_clear(board, from_pos, to_pos)


class Horse(Piece):
    def is_valid_move(self, board, from_pos, to_pos):
        fr, fc = from_pos
        tr, tc = to_pos
        dr, dc = abs(tr - fr), abs(tc - fc)
        if not ((dr == 2 and dc == 1) or (dr == 1 and dc == 2)):
            return False
        # Check blocking piece at the "leg" position
        if dr == 2:
            block_pos = (fr + (1 if tr > fr else -1), fc)
        else:
            block_pos = (fr, fc + (1 if tc > fc else -1))
        if board.get_piece(block_pos) is not None:
            return False
        return True


class Cannon(Piece):
    def is_valid_move(self, board, from_pos, to_pos):
        fr, fc = from_pos
        tr, tc = to_pos
        # Must move along rank or file
        if fr != tr and fc != tc:
            return False
        target = board.get_piece(to_pos)
        pieces_between = _count_pieces_between(board, from_pos, to_pos)
        if target is None:
            # Non-capture: path must be clear
            return pieces_between == 0
        else:
            # Capture: must jump exactly one piece (screen)
            return pieces_between == 1


class Elephant(Piece):
    def is_valid_move(self, board, from_pos, to_pos):
        fr, fc = from_pos
        tr, tc = to_pos
        # Must move exactly 2 steps diagonally
        if abs(tr - fr) != 2 or abs(tc - fc) != 2:
            return False
        # Cannot cross the river (Red: rows 1-5, Black: rows 6-10)
        if self.color == 'Red' and tr > 5:
            return False
        if self.color == 'Black' and tr < 6:
            return False
        # Check midpoint (eye) is not blocked
        mid = ((fr + tr) // 2, (fc + tc) // 2)
        if board.get_piece(mid) is not None:
            return False
        return True


class Soldier(Piece):
    def is_valid_move(self, board, from_pos, to_pos):
        fr, fc = from_pos
        tr, tc = to_pos
        # Must move exactly one step
        if abs(fr - tr) + abs(fc - tc) != 1:
            return False
        # Cannot move backward
        if self.color == 'Red' and tr < fr:
            return False
        if self.color == 'Black' and tr > fr:
            return False
        # Before crossing river: can only move forward (no sideways)
        if self.color == 'Red' and fr <= 5 and fr == tr:
            return False
        if self.color == 'Black' and fr >= 6 and fr == tr:
            return False
        return True
