import re
from behave import given, when, then
from src.board import Board
from src.game_engine import GameEngine
from src.pieces import General, Guard, Rook, Horse, Cannon, Elephant, Soldier

PIECE_MAP = {
    'General': General,
    'Guard': Guard,
    'Rook': Rook,
    'Horse': Horse,
    'Cannon': Cannon,
    'Elephant': Elephant,
    'Soldier': Soldier,
}


def parse_position(pos_str):
    """Parse '(row, col)' string into (row, col) tuple."""
    match = re.match(r'\((\d+),\s*(\d+)\)', pos_str)
    return (int(match.group(1)), int(match.group(2)))


def parse_piece_description(piece_str):
    """Parse 'Red General' or 'Black Soldier' into (color, piece_class)."""
    parts = piece_str.strip().split()
    color = parts[0]
    piece_type = parts[1]
    return color, PIECE_MAP[piece_type]


@given('the board is empty except for a {color} {piece_type} at ({row:d}, {col:d})')
def step_board_single_piece(context, color, piece_type, row, col):
    context.board = Board()
    piece_class = PIECE_MAP[piece_type]
    piece = piece_class(color, (row, col))
    context.board.place_piece(piece)
    context.engine = GameEngine(context.board)


@given('the board has:')
def step_board_with_pieces(context, **kwargs):
    context.board = Board()
    for row in context.table:
        piece_str = row['Piece']
        pos_str = row['Position']
        color, piece_class = parse_piece_description(piece_str)
        position = parse_position(pos_str)
        piece = piece_class(color, position)
        context.board.place_piece(piece)
    context.engine = GameEngine(context.board)


@when('Red moves the {piece_type} from ({from_row:d}, {from_col:d}) to ({to_row:d}, {to_col:d})')
def step_move_piece(context, piece_type, from_row, from_col, to_row, to_col):
    from_pos = (from_row, from_col)
    to_pos = (to_row, to_col)
    context.move_result = context.engine.make_move(from_pos, to_pos)


@then('the move is legal')
def step_move_is_legal(context):
    assert context.move_result['legal'] is True, \
        f"Expected move to be legal but got: {context.move_result}"


@then('the move is illegal')
def step_move_is_illegal(context):
    assert context.move_result['legal'] is False, \
        f"Expected move to be illegal but got: {context.move_result}"


@then('Red wins immediately')
def step_red_wins(context):
    assert context.move_result['legal'] is True, \
        f"Expected move to be legal but got: {context.move_result}"
    assert context.move_result['win'] is True, \
        f"Expected Red to win but got: {context.move_result}"


@then('the game is not over just from that capture')
def step_game_continues(context):
    assert context.move_result['legal'] is True, \
        f"Expected move to be legal but got: {context.move_result}"
    assert context.move_result['win'] is False, \
        f"Expected game to continue but got: {context.move_result}"
