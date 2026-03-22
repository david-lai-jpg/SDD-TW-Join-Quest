class Board:
    def __init__(self):
        # 9 columns (1-9), 10 rows (1-10)
        self._grid = {}

    def place_piece(self, piece):
        self._grid[piece.position] = piece

    def get_piece(self, position):
        return self._grid.get(position)

    def remove_piece(self, position):
        if position in self._grid:
            del self._grid[position]

    def get_all_pieces(self):
        return list(self._grid.values())
