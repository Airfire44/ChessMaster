import pygame
import random

pygame.init()

WIDTH, HEIGHT = 800, 800
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess Game")

WHITE = (240, 217, 181)  # Beige clair pour cases claires
BROWN = (181, 136, 99)   # Marron pour cases foncées
YELLOW = (255, 255, 0)   # Jaune pour surlignages

SQUARE_SIZE = WIDTH // 8

def load_piece(name):
    img = pygame.image.load(f"images/{name}.png")
    return pygame.transform.scale(img, (SQUARE_SIZE, SQUARE_SIZE))

# Chargement des images
PIECE_IMAGES = {
    "r": load_piece("black_rook"),
    "n": load_piece("black_knight"),
    "b": load_piece("black_bishop"),
    "q": load_piece("black_queen"),
    "k": load_piece("black_king"),
    "p": load_piece("black_pawn"),
    "R": load_piece("white_rook"),
    "N": load_piece("white_knight"),
    "B": load_piece("white_bishop"),
    "Q": load_piece("white_queen"),
    "K": load_piece("white_king"),
    "P": load_piece("white_pawn"),
}

# Plateau initial
BOARD = [
    ["r","n","b","q","k","b","n","r"],
    ["p","p","p","p","p","p","p","p"],
    [" "," "," "," "," "," "," "," "],
    [" "," "," "," "," "," "," "," "],
    [" "," "," "," "," "," "," "," "],
    [" "," "," "," "," "," "," "," "],
    ["P","P","P","P","P","P","P","P"],
    ["R","N","B","Q","K","B","N","R"]
]

# Variables pour tracker les mouvements
king_moved = {'white': False, 'black': False}
rook_moved = {'white': {'left': False, 'right': False}, 'black': {'left': False, 'right': False}}
last_double_move = None  # (row, col) du pion qui a fait un double mouvement

def find_king(player, board=None):
    if board is None:
        board = BOARD
    king = 'K' if player == 'white' else 'k'
    for r in range(8):
        for c in range(8):
            if board[r][c] == king:
                return (r, c)
    return None

def is_adjacent(pos1, pos2):
    return abs(pos1[0] - pos2[0]) <= 1 and abs(pos1[1] - pos2[1]) <= 1

def is_in_check(player):
    king_pos = find_king(player)
    if not king_pos:
        return False
    opponent = 'black' if player == 'white' else 'white'
    for r in range(8):
        for c in range(8):
            piece = BOARD[r][c]
            if piece != " " and piece.isupper() == (opponent == 'white'):
                piece_player = 'white' if piece.isupper() else 'black'
                moves = get_piece_moves(r, c, piece_player, check_check=False)
                if king_pos in moves:
                    return True
    return False

def is_checkmate(player):
    if not is_in_check(player):
        return False
    for r in range(8):
        for c in range(8):
            piece = BOARD[r][c]
            if piece != " " and piece.isupper() == (player == 'white'):
                moves = get_piece_moves(r, c, player)
                if moves:
                    return False
    return True

def is_king_attacked(player, board=None):
    if board is None:
        board = BOARD
    king_pos = find_king(player, board)
    if not king_pos:
        return False
    opponent = 'black' if player == 'white' else 'white'
    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece != " " and piece.isupper() == (opponent == 'white'):
                piece_player = 'white' if piece.isupper() else 'black'
                moves = get_piece_moves(r, c, piece_player, check_check=False, board=board)
                if king_pos in moves:
                    return True
    return False

def is_square_attacked(square, by_player, board):
    # Vérifier si square est attaquée par by_player
    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece != " " and piece.isupper() == (by_player == 'white'):
                piece_player = 'white' if piece.isupper() else 'black'
                moves = get_piece_moves(r, c, piece_player, check_check=False, board=board)
                if square in moves:
                    return True
    return False

def simulate_move(start, end):
    board_copy = [row[:] for row in BOARD]
    piece = board_copy[start[0]][start[1]]
    board_copy[end[0]][end[1]] = piece
    board_copy[start[0]][start[1]] = " "
    return board_copy

def undo_move(start, end, piece, target):
    BOARD[start[0]][start[1]] = piece
    BOARD[end[0]][end[1]] = target

def draw_board(selected_piece=None, current_player='white', game_over=False, winner=None):
    WIN.fill(WHITE)
    for row in range(8):
        for col in range(8):
            color = BROWN if (row + col) % 2 == 0 else WHITE
            pygame.draw.rect(WIN, color, (col*SQUARE_SIZE, row*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
            piece = BOARD[row][col]
            if piece != " ":
                WIN.blit(PIECE_IMAGES[piece], (col*SQUARE_SIZE, row*SQUARE_SIZE))
    # Affiche les coups possibles
    if selected_piece and not game_over:
        moves = get_piece_moves(selected_piece[0], selected_piece[1], current_player)
        for move in moves:
            pygame.draw.circle(WIN, YELLOW,
                (move[1]*SQUARE_SIZE + SQUARE_SIZE//2,
                 move[0]*SQUARE_SIZE + SQUARE_SIZE//2), 15)
    
    if game_over and winner:
        font = pygame.font.SysFont(None, 72)
        if winner == 'white':
            message = "ECHEC ET MAT, VICTOIRE DES BLANS"
        else:
            message = "ECHEC ET MAT,VICTOIRE DES NOIRS"
        text = font.render(message, True, (255, 0, 0))
        text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2))
        WIN.blit(text, text_rect)
    
    pygame.display.update()

def get_piece_moves(row, col, player=None, check_check=True, board=None):
    if board is None:
        board = BOARD
    piece = board[row][col]
    moves = []

    if piece == " ":
        return moves

    if player is None:
        player = 'white' if piece.isupper() else 'black'

    # PIONS
    if piece.lower() == "p":
        direction = -1 if piece.isupper() else 1
        # Avancer 1 case
        if 0 <= row + direction < 8 and board[row + direction][col] == " ":
            moves.append((row + direction, col))
            # Avancer 2 cases depuis la position initiale
            if (piece.isupper() and row == 6) or (piece.islower() and row == 1):
                if board[row + 2*direction][col] == " ":
                    moves.append((row + 2*direction, col))
        # Manger diagonale
        for dc in [-1, 1]:
            c = col + dc
            r = row + direction
            if 0 <= r < 8 and 0 <= c < 8:
                target = board[r][c]
                if target.isalpha() and target.isupper() != piece.isupper():
                    moves.append((r, c))
        # Ajouter attaques sur cases vides pour vérification d'échec
        if not check_check:
            for dc in [-1, 1]:
                c = col + dc
                r = row + direction
                if 0 <= r < 8 and 0 <= c < 8:
                    moves.append((r, c))
        # Prise en passant
        if last_double_move is not None:
            lr, lc = last_double_move
            if abs(lc - col) == 1:
                if piece.isupper() and lr == 3 and row == 4:  # Pion blanc à rangée 4, capture pion noir à rangée 3
                    moves.append((3, lc))
                elif not piece.isupper() and lr == 4 and row == 3:  # Pion noir à rangée 3, capture pion blanc à rangée 4
                    moves.append((4, lc))

    # CAVALIER
    elif piece.lower() == "n":
        directions = [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]
        for d in directions:
            r, c = row + d[0], col + d[1]
            if 0 <= r < 8 and 0 <= c < 8:
                target = board[r][c]
                if target == " " or target.isupper() != piece.isupper():
                    moves.append((r,c))

    # TOUR
    elif piece.lower() == "r":
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            r, c = row, col
            while True:
                r += dr
                c += dc
                if 0 <= r < 8 and 0 <= c < 8:
                    target = board[r][c]
                    if target == " ":
                        moves.append((r,c))
                    elif target.isupper() != piece.isupper():
                        moves.append((r,c))
                        break
                    else:
                        break
                else:
                    break

    # FOU
    elif piece.lower() == "b":
        for dr, dc in [(-1,-1),(-1,1),(1,-1),(1,1)]:
            r, c = row, col
            while True:
                r += dr
                c += dc
                if 0 <= r < 8 and 0 <= c < 8:
                    target = board[r][c]
                    if target == " ":
                        moves.append((r,c))
                    elif target.isupper() != piece.isupper():
                        moves.append((r,c))
                        break
                    else:
                        break
                else:
                    break

    # DAME
    elif piece.lower() == "q":
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]:
            r, c = row, col
            while True:
                r += dr
                c += dc
                if 0 <= r < 8 and 0 <= c < 8:
                    target = board[r][c]
                    if target == " ":
                        moves.append((r,c))
                    elif target.isupper() != piece.isupper():
                        moves.append((r,c))
                        break
                    else:
                        break
                else:
                    break

    # ROI
    elif piece.lower() == "k":
        player = 'white' if piece.isupper() else 'black'
        for dr in [-1,0,1]:
            for dc in [-1,0,1]:
                if dr == 0 and dc == 0:
                    continue
                r, c = row + dr, col + dc
                if 0 <= r < 8 and 0 <= c < 8:
                    target = BOARD[r][c]
                    if target == " " or target.isupper() != piece.isupper():
                        # Vérifier que le roi ne se place pas adjacent à l'autre roi
                        other_king_pos = find_king('black' if player == 'white' else 'white')
                        if other_king_pos and is_adjacent((r, c), other_king_pos):
                            continue
                        moves.append((r,c))
        
        # Roque
        if not king_moved[player]:
            # Petit roque
            if not rook_moved[player]['right']:
                if player == 'white':
                    if BOARD[7][5] == " " and BOARD[7][6] == " ":
                        if not is_in_check(player):
                            # Vérifier cases attaquées
                            attacked = False
                            for pr in range(8):
                                for pc in range(8):
                                    p = BOARD[pr][pc]
                                    if p != " " and p.isupper() != piece.isupper():
                                        piece_player = 'white' if p.isupper() else 'black'
                                        mvs = get_piece_moves(pr, pc, piece_player, check_check=False)
                                        if (7,5) in mvs or (7,6) in mvs:
                                            attacked = True
                                            break
                                if attacked:
                                    break
                            if not attacked:
                                moves.append((7,6))  # g1
                else:  # black
                    if BOARD[0][5] == " " and BOARD[0][6] == " ":
                        if not is_in_check(player):
                            attacked = False
                            for pr in range(8):
                                for pc in range(8):
                                    p = BOARD[pr][pc]
                                    if p != " " and p.isupper() != piece.isupper():
                                        piece_player = 'white' if p.isupper() else 'black'
                                        mvs = get_piece_moves(pr, pc, piece_player, check_check=False)
                                        if (0,5) in mvs or (0,6) in mvs:
                                            attacked = True
                                            break
                                if attacked:
                                    break
                            if not attacked:
                                moves.append((0,6))  # g8
            
            # Grand roque
            if not rook_moved[player]['left']:
                if player == 'white':
                    if BOARD[7][1] == " " and BOARD[7][2] == " " and BOARD[7][3] == " ":
                        if not is_in_check(player):
                            attacked = False
                            for pr in range(8):
                                for pc in range(8):
                                    p = BOARD[pr][pc]
                                    if p != " " and p.isupper() != piece.isupper():
                                        piece_player = 'white' if p.isupper() else 'black'
                                        mvs = get_piece_moves(pr, pc, piece_player, check_check=False)
                                        if (7,2) in mvs or (7,3) in mvs:
                                            attacked = True
                                            break
                                if attacked:
                                    break
                            if not attacked:
                                moves.append((7,2))  # c1
                else:  # black
                    if BOARD[0][1] == " " and BOARD[0][2] == " " and BOARD[0][3] == " ":
                        if not is_in_check(player):
                            attacked = False
                            for pr in range(8):
                                for pc in range(8):
                                    p = BOARD[pr][pc]
                                    if p != " " and p.isupper() != piece.isupper():
                                        piece_player = 'white' if p.isupper() else 'black'
                                        mvs = get_piece_moves(pr, pc, piece_player, check_check=False)
                                        if (0,2) in mvs or (0,3) in mvs:
                                            attacked = True
                                            break
                                if attacked:
                                    break
                            if not attacked:
                                moves.append((0,2))  # c8

    # Filtrer les mouvements qui mettent le roi en échec
    if check_check:
        valid_moves = []
        for move in moves:
            board_after = simulate_move((row, col), move)
            if not is_king_attacked(player, board_after):
                valid_moves.append(move)
        moves = valid_moves

    return moves

def main():
    selected_piece = None
    current_player = 'white'
    run = True
    game_over = False
    winner = None

    try:
        while run:
            draw_board(selected_piece, current_player, game_over, winner)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    run = False

                elif event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                    pos = pygame.mouse.get_pos()
                    row, col = pos[1] // SQUARE_SIZE, pos[0] // SQUARE_SIZE

                    if selected_piece:
                        moves = get_piece_moves(selected_piece[0], selected_piece[1], current_player)
                        if (row, col) in moves:
                            # Effectuer le mouvement
                            piece = BOARD[selected_piece[0]][selected_piece[1]]
                            
                            # Gérer prise en passant
                            if piece.lower() == 'p' and col != selected_piece[1] and BOARD[row][col] == " ":
                                # Supprimer le pion capturé en passant
                                BOARD[last_double_move[0]][last_double_move[1]] = " "
                            
                            BOARD[row][col] = piece
                            BOARD[selected_piece[0]][selected_piece[1]] = " "
                            
                            # Gérer double mouvement de pion
                            if piece.lower() == 'p' and abs(row - selected_piece[0]) == 2:
                                last_double_move = (row, col)
                            else:
                                last_double_move = None
                            
                            # Gérer le roque
                            if piece.lower() == 'k':
                                if abs(col - selected_piece[1]) == 2:  # Roque
                                    if col == 6:  # Petit roque
                                        if current_player == 'white':
                                            BOARD[7][5] = BOARD[7][7]
                                            BOARD[7][7] = " "
                                        else:
                                            BOARD[0][5] = BOARD[0][7]
                                            BOARD[0][7] = " "
                                    elif col == 2:  # Grand roque
                                        if current_player == 'white':
                                            BOARD[7][3] = BOARD[7][0]
                                            BOARD[7][0] = " "
                                        else:
                                            BOARD[0][3] = BOARD[0][0]
                                            BOARD[0][0] = " "
                                king_moved[current_player] = True
                            elif piece.lower() == 'r':
                                if current_player == 'white':
                                    if selected_piece[1] == 0:
                                        rook_moved['white']['left'] = True
                                    elif selected_piece[1] == 7:
                                        rook_moved['white']['right'] = True
                                else:
                                    if selected_piece[1] == 0:
                                        rook_moved['black']['left'] = True
                                    elif selected_piece[1] == 7:
                                        rook_moved['black']['right'] = True
                            
                            # Vérifier échec et mat
                            opponent = 'black' if current_player == 'white' else 'white'
                            if is_checkmate(opponent):
                                game_over = True
                                winner = current_player
                            
                            # Changer de joueur
                            current_player = opponent
                        selected_piece = None
                    else:
                        piece = BOARD[row][col]
                        if piece != " " and piece.isupper() == (current_player == 'white'):
                            selected_piece = (row, col)

    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()

    pygame.quit()

if __name__ == "__main__":
    main()