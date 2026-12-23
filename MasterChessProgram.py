import pygame
import random

pygame.init()

WIDTH, HEIGHT = 800, 800 # Taille de la fenêtre
WIN = pygame.display.set_mode((WIDTH, HEIGHT)) # Crée la fenêtre de jeu
pygame.display.set_caption("Chess Game") # Titre de la fenêtre

WHITE = (240, 217, 181)  # Beige clair pour cases claires
BROWN = (181, 136, 99)   # Marron pour cases foncées
YELLOW = (255, 255, 0)   # Jaune pour surlignages

SQUARE_SIZE = WIDTH // 8

def load_piece(name):
    img = pygame.image.load(f"C:\\Users\\jules\\OneDrive\\Desktop\\Cours Python\\images\\{name}.png")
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

# Variables pour tracker les mouvements pour le roque et la prise en passant
king_moved = {'white': False, 'black': False}
rook_moved = {'white': {'left': False, 'right': False}, 'black': {'left': False, 'right': False}}
last_double_move = None 


# la fonction cherche le roi sur l'echiquier
def trouver_roi(joueur, plateau=None):
    if plateau is None:
        plateau = BOARD
    king = 'K' if joueur == 'white' else 'k' # majuscule pour les blanc et minuscule pour les noirs
    for l in range(8):
        for c in range(8):
            if plateau[l][c] == king:
                return (l, c)  # cherche et renvoi les coordonnées du roi"


# la fonction sert à empêcher 2 roi d'être côte à côte
def roi_adjacent(pos1, pos2): 
    return abs(pos1[0] - pos2[0]) <= 1 and abs(pos1[1] - pos2[1]) <= 1 


def echec(joueur):
    king_pos = trouver_roi(joueur)  # Cherche la position du roi du joueur
    if not king_pos:
        return False  # Si le roi n'existe pas, pas d'échec
    adversaire = 'black' if joueur == 'white' else 'white'  # Détermine l'adversaire
    for l in range(8):  # Parcourt toutes les lignes
        for c in range(8):  # Parcourt toutes les colonnes
            piece = BOARD[l][c]  # Récupère la pièce sur cette case
            if piece != " " and piece.isupper() == (adversaire == 'white'):  # Vérifie que la case n'est pas vide et la pièce appartient à l'adversaire
                piece_joueur = 'white' if piece.isupper() else 'black'  # Détermine la couleur de la pièce
                moves = get_piece_moves(l, c, piece_joueur, check_check=False)  
                # Récupère toutes les cases attaquées par cette pièce
                # check_check=False = on ignore les vérifications d'échec
                if king_pos in moves:
                    return True  # Le roi est attaqué → échec
    return False  # Aucune pièce adverse n'attaque le roi


def is_checkmate(joueur):
    if not echec(joueur):
        return False  # Si le joueur n'est pas en échec, il ne peut pas être échec et mat
    for l in range(8):
        for c in range(8):
            piece = BOARD[l][c]
            if piece != " " and piece.isupper() == (joueur == 'white'):
                moves = get_piece_moves(l, c, joueur)# Récupère tous les coups légaux de cette pièce
                if moves:
                    return False
                    # Si au moins un coup est possible, alors il n'y a pas mat
    return True
    # Le joueur est en échec ET aucun coup ne peut le sauver donc mat


def is_king_attacked(joueur, plateau=None):
    king_pos = trouver_roi(joueur, plateau)
    adversaire = 'black' if joueur == 'white' else 'white'
    for l in range(8):
        for c in range(8):
            piece = plateau[l][c]
            # Récupère la pièce sur cette case
            if piece != " " and piece.isupper() == (adversaire == 'white'): # Vérifie que : la case n'est pas vide et la pièce appartient à l'adversaire
                piece_player = 'white' if piece.isupper() else 'black'
                moves = get_piece_moves(l, c, piece_player, check_check=False, board=plateau)
                # Calcule toutes les cases attaquées par cette pièce
                if king_pos in moves:
                    return True  # Le roi est attaqué
    return False  # Aucune pièce adverse n'attaque le roi

def is_square_attacked(case, par_joueur, plateau=None):
    for l in range(8):
        for c in range(8):
            piece = plateau[l][c]
            if piece != " " and piece.isupper() == (par_joueur == 'white'):
                piece_player = 'white' if piece.isupper() else 'black'
                moves = get_piece_moves(l, c, piece_player, check_check=False, board=plateau) # calcule toutes les cases attaquées par cette pièce
                if case in moves:
                    return True # la case demandée est attaquée
    return False
    # Aucune pièce n'attaque cette case

def simulate_move(start, end):
    board_copy = [row[:] for row in BOARD] # Crée une copie du plateau pour éviter de modifier le vrai plateau
    piece = board_copy[start[0]][start[1]] # Récupère la pièce située sur la case de départ
    board_copy[end[0]][end[1]] = piece # Place la pièce sur la case d'arrivée
    board_copy[start[0]][start[1]] = " " # Vide l'ancienne case de la pièce
    return board_copy # Retourne le nouveau plateau après le coup simulé


def draw_board(selection_piece=None, joueur_actuel='white', defaite=False, gagnant=None): # Affiche le plateau de jeu et les éléments graphiques
    WIN.fill(WHITE)
    for row in range(8):
        for col in range(8):
            color = BROWN if (row + col) % 2 == 0 else WHITE # Alterne les couleurs des cases : pair = marron, impair = blanc
            pygame.draw.rect(WIN,color,(col*SQUARE_SIZE, row*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))# Dessine une case du plateau
            piece = BOARD[row][col] # Récupère la pièce présente sur cette case
            if piece != " ": # Vérifie que la case n'est pas vide
                WIN.blit( PIECE_IMAGES[piece],(col*SQUARE_SIZE, row*SQUARE_SIZE)) # Affiche l'image de la pièce sur la case

    # Affiche les coups possibles
    if selection_piece and not defaite:
        moves = get_piece_moves(selection_piece[0],selection_piece[1],joueur_actuel) # Récupère tous les mouvements possibles de la pièce sélectionnée
        for move in moves: # Parcourt chaque mouvement possible
            pygame.draw.circle(WIN,YELLOW,(move[1]*SQUARE_SIZE + SQUARE_SIZE//2,move[0]*SQUARE_SIZE + SQUARE_SIZE//2),15)
        # Dessine un cercle jaune au centre de chaque case jouable
    
    if defaite and gagnant:
        font = pygame.font.SysFont(None, 72) # Crée une police de caractères système de taille 72
        if gagnant == 'white':
            message = "ECHEC ET MAT, VICTOIRE DES BLANS"
        else:
            message = "ECHEC ET MAT,VICTOIRE DES NOIRS"
        text = font.render(message, True, (255, 0, 0)) # Rend le message en rouge avec la police définie
        text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2)) # Calcule la position du texte pour qu'il soit centré sur l'écran
        WIN.blit(text, text_rect) # Affiche le texte rendu sur la fenêtre
    pygame.display.update() # affiche le message de victoire

def get_piece_moves(ligne, col, joueur=None, check_check=True, board=None): # Calcul de tous les mouvements légaux d'une pièce
    if board is None:
        board = BOARD  # Utilise le plateau principal si aucun plateau n'est donné
    piece = board[ligne][col] # Récupère la pièce située sur cette case
    moves = [] # Liste des mouvements possibles
    if piece == " ":
        return moves # Si la case est vide → aucun mouvement
    if joueur is None:
        joueur = 'white' if piece.isupper() else 'black' # Détermine automatiquement la couleur de la pièce

    # PIONS
    if piece.lower() == "p":
        direction = -1 if piece.isupper() else 1 # Blanc monte (-1), Noir descend (+1)

        # Avancer de 1 case 
        if 0 <= ligne + direction < 8 and board[ligne + direction][col] == " ":
            moves.append((ligne + direction, col))
            # Ajoute le movement d'avancer d'une case

            #  Avancer de 2 cases depuis la position initiale
            if (piece.isupper() and ligne == 6) or (piece.islower() and ligne == 1):
                if board[ligne + 2*direction][col] == " ":
                    moves.append((ligne + 2*direction, col))
                    # Ajoute le movement d'avancer de deux cases depuis la position initiale

        # Captures diagonales
        for dc in [-1, 1]:
            c = col + dc
            l = ligne + direction
            if 0 <= l < 8 and 0 <= c < 8:
                cible = board[l][c]
                if cible.isalpha() and cible.isupper() != piece.isupper(): # verifie qu'il y a une piece + ennemie sur la case diagonale
                    moves.append((l, c)) # ajoute la case comme movement possible
                    # Capture diagonale

        # Cases attaquées (pour détection d'échec)
        if not check_check:
            for dc in [-1, 1]:
                c = col + dc
                l = ligne + direction
                if 0 <= l < 8 and 0 <= c < 8:
                    moves.append((l, c)) # permet d'empecher le rooi d'aller en diago d'un pion

        # Prise en passant 
        if last_double_move is not None: # Vérification si le pion adverse est adjacent horizontalement au pion courant
            dl, dc = last_double_move
            if abs(dc - col) == 1: # Vérifie si le pion adverse est adjacent
                if piece.isupper() and dl == 3 and ligne == 4:
                    moves.append((3, dc)) # Prise en passant blanche
                elif not piece.isupper() and dl == 4 and ligne == 3:
                    moves.append((4, dc)) # Prise en passant noire

    # CAVALIER
    elif piece.lower() == "n":
        directions = [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)] # Tous les déplacements possibles du cavalier
        for d in directions:
            l, c = ligne + d[0], col + d[1]
            if 0 <= l < 8 and 0 <= c < 8: # Vérifie que la case est dans le plateau
                target = board[l][c]
                if target == " " or target.isupper() != piece.isupper():
                    moves.append((l,c)) # Le cavalier peut : aller sur une case vide et capturer une pièce adverse

    # TOUR
    elif piece.lower() == "r":
        for dl, dc in [(-1,0),(1,0),(0,-1),(0,1)]:  # Haut, bas, gauche, droite
            l, c = ligne, col
            while True:
                l += dl
                c += dc
                # Continue dans la direction choisie
                if 0 <= l < 8 and 0 <= c < 8: # Vérifie que la case est dans le plateau
                    target = board[l][c]
                    if target == " ":
                        moves.append((l,c)) # La tour peut avancer
                    elif target.isupper() != piece.isupper():
                        moves.append((l,c)) # Capture possible
                        break # Stop après capture
                    else:
                        break # Pièce alliée bloque
                else:
                    break # Sortie du plateau

    # FOU
    elif piece.lower() == "b":
        for dl, dc in [(-1,-1),(-1,1),(1,-1),(1,1)]: # Les 4 diagonaleS
            l, c = ligne, col
            while True:
                l += dl
                c += dc
                # Continue dans la direction choisie
                if 0 <= l < 8 and 0 <= c < 8: # Vérifie que la case est dans le plateau
                    target = board[l][c]
                    if target == " ":
                        moves.append((l,c)) # Le fou peut avancer
                    elif target.isupper() != piece.isupper():
                        moves.append((l,c)) # Le fou peut capturer
                        break # Stop après capture
                    else:
                        break # Pièce alliée bloque
                else:
                    break   # Sortie du plateau


    # DAME
    elif piece.lower() == "q":

        for dl, dc in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]: # Combinaison tour + fou
            l, c = ligne, col
            while True:
                l += dl
                c += dc
                if 0 <= l < 8 and 0 <= c < 8:
                    target = board[l][c]
                    if target == " ":
                        moves.append((l,c))
                    elif target.isupper() != piece.isupper():
                        moves.append((l,c))
                        break
                    else:
                        break
                else:
                    break

    # ROI
    elif piece.lower() == "k":
        player = 'white' if piece.isupper() else 'black' # Détermine le joueur du roi
        for dl in [-1,0,1]:
            for dc in [-1,0,1]:
                l, c = ligne + dl, col + dc
                if 0 <= l < 8 and 0 <= c < 8:
                    target = BOARD[l][c]
                    if target == " " or target.isupper() != piece.isupper():# Le roi peut : avancer ou capturer
                        autre_pos_roi = trouver_roi('black' if player == 'white' else 'white') # Trouve le roi adverse
                        moves.append((l,c)) # Ajoute le mouvement du roi

        # PETIT ROQUE
        if not king_moved[player]: # Le roi ne doit jamais avoir bougé
            if not rook_moved[player]['right']: # La tour droite ne doit jamais avoir bougé
                if joueur == 'white':
                    if BOARD[7][5] == " " and BOARD[7][6] == " ": # Vérifie que les cases sont libres
                        if not echec(player): # Le roi ne doit pas être en échec
                            attacked = False
                            for dl in range(8):
                                for dc in range(8):
                                    p = BOARD[dl][dc]
                                    if p != " " and p.isupper() != piece.isupper():
                                        piece_player = 'white' if p.isupper() else 'black'
                                        mvs = get_piece_moves(dl, dc, piece_player, check_check=False)
                                        if (7,5) in mvs or (7,6) in mvs:
                                            attacked = True
                                            break # Une case du roque est attaquée : on peut pas roquer
                                if attacked:
                                    break
                            if not attacked:
                                moves.append((7,6))# Ajoute le petit roque blanc
                else:  # black
                    if BOARD[0][5] == " " and BOARD[0][6] == " ":
                        if not echec(joueur):
                            attacked = False
                            for dl in range(8):
                                for dc in range(8):
                                    p = BOARD[dl][dc]
                                    if p != " " and p.isupper() != piece.isupper():
                                        piece_player = 'white' if p.isupper() else 'black'
                                        mvs = get_piece_moves(dl, dc, piece_player, check_check=False)
                                        if (0,5) in mvs or (0,6) in mvs:
                                            attacked = True
                                            break
                                if attacked:
                                    break
                            if not attacked:
                                moves.append((0,6))  # petit roque noir
            # Grand roque
            if not rook_moved[joueur]['left']:
                if joueur == 'white':
                    if BOARD[7][1] == " " and BOARD[7][2] == " " and BOARD[7][3] == " ":
                        if not echec(joueur):
                            attacked = False
                            for dl in range(8):
                                for dc in range(8):
                                    p = BOARD[dl][dc]
                                    if p != " " and p.isupper() != piece.isupper():
                                        piece_player = 'white' if p.isupper() else 'black'
                                        mvs = get_piece_moves(dl, dc, piece_player, check_check=False)
                                        if (7,2) in mvs or (7,3) in mvs:
                                            attacked = True
                                            break
                                if attacked:
                                    break
                            if not attacked:
                                moves.append((7,2))  # grand roque blanc
                else:  # black
                    if BOARD[0][1] == " " and BOARD[0][2] == " " and BOARD[0][3] == " ":
                        if not echec(joueur):
                            attacked = False
                            for dl in range(8):
                                for dc in range(8):
                                    p = BOARD[dl][dc]
                                    if p != " " and p.isupper() != piece.isupper():
                                        piece_player = 'white' if p.isupper() else 'black'
                                        mvs = get_piece_moves(dl, dc, piece_player, check_check=False)
                                        if (0,2) in mvs or (0,3) in mvs:
                                            attacked = True
                                            break
                                if attacked:
                                    break
                            if not attacked:
                                moves.append((0,2))  # grand roque noir

    # regarder les mouvements qui mettent le roi en échec
    if check_check:
        valid_moves = []  # Liste qui stock les coups valides
        for move in moves:  # On parcourt tous les coups possibles
            board_after = simulate_move((ligne, col), move)  # On simule le coup sur un plateau temporaire
            if not is_king_attacked(joueur, board_after):  # On vérifie si le roi n'est pas en échec après ce coup
                valid_moves.append(move)  # Si le roi est en sécurité, on garde le coup
        moves = valid_moves  # On remplace la liste des coups par ceux qui sont légaux
    return moves  # On retourne la liste finale des coups valides

def main():  # Fonction pour bouger les pièces (le plus important)
    selected_piece = None  # Case actuellement sélectionnée (aucune au début)
    current_player = 'white'  # Les blancs commencent
    run = True  # Boucle qui fait tourner le jeu
    winner = None  # Aucun gagnant au début

    try:  # Gestion des erreurs pour éviter un crash brutal
        while run:  # Boucle principale du jeu
            draw_board(selected_piece, current_player, game_over, winner)  # Affiche le plateau

            for event in pygame.event.get():  # Parcourt tous les événements pygame
                if event.type == pygame.QUIT:  # Si on ferme la fenêtre
                    run = False  # On quitte la boucle

                elif event.type == pygame.MOUSEBUTTONDOWN and not game_over:  # Clic souris si partie pas finie
                    pos = pygame.mouse.get_pos()  # Récupère position de la souris
                    row, col = pos[1] // SQUARE_SIZE, pos[0] // SQUARE_SIZE  # Convertit en coordonnées de case

                    if selected_piece:  # Si une pièce est déjà sélectionnée
                        moves = get_piece_moves(selected_piece[0], selected_piece[1], current_player)  # Liste des coups possibles

                        if (row, col) in moves:  # Si le coup est valide
                            piece = BOARD[selected_piece[0]][selected_piece[1]]  # Récupère la pièce

                            # Gérer prise en passant
                            if piece.lower() == 'p' and col != selected_piece[1] and BOARD[row][col] == " ":  # Pion capture en diagonale sans pièce
                                BOARD[last_double_move[0]][last_double_move[1]] = " "  # Supprime le pion capturé en passant

                            BOARD[row][col] = piece  # Place la pièce sur la nouvelle case
                            BOARD[selected_piece[0]][selected_piece[1]] = " "  # Vide l'ancienne case

                            # Gérer double mouvement de pion
                            if piece.lower() == 'p' and abs(row - selected_piece[0]) == 2:  # Si pion avance de 2 cases
                                last_double_move = (row, col)  # Enregistre le coup pour prise en passant
                            else:
                                last_double_move = None  # Réinitialise sinon

                            # Gérer le roque
                            if piece.lower() == 'k':  # Si c'est un roi
                                if abs(col - selected_piece[1]) == 2:  # Détection du roque
                                    if col == 6:  # Petit roque
                                        if current_player == 'white':
                                            BOARD[7][5] = BOARD[7][7]  # Tour blanche déplacée
                                            BOARD[7][7] = " "  # Case de la tour vide
                                        else:
                                            BOARD[0][5] = BOARD[0][7]  # Tour noire déplacée
                                            BOARD[0][7] = " "  # Case vide
                                    elif col == 2:  # Grand roque
                                        if current_player == 'white':
                                            BOARD[7][3] = BOARD[7][0]  # Tour blanche déplacée
                                            BOARD[7][0] = " "  # Case vide
                                        else:
                                            BOARD[0][3] = BOARD[0][0]  # Tour noire déplacée
                                            BOARD[0][0] = " "  # Case vide

                                king_moved[current_player] = True  # Marque que le roi a bougé

                            elif piece.lower() == 'r':  # Si c'est une tour
                                if current_player == 'white':  # Tour blanche
                                    if selected_piece[1] == 0:
                                        rook_moved['white']['left'] = True  # Tour gauche bougée
                                    elif selected_piece[1] == 7:
                                        rook_moved['white']['right'] = True  # Tour droite bougée
                                else:
                                    if selected_piece[1] == 0:
                                        rook_moved['black']['left'] = True  # Tour gauche noire bougée
                                    elif selected_piece[1] == 7:
                                        rook_moved['black']['right'] = True  # Tour droite noire bougée

                            # Vérifier échec et mat
                            adversaire = 'black' if current_player == 'white' else 'white'  # Change de joueur
                            if is_checkmate(adversaire):  # Si adversaire est échec et mat
                                game_over = True  # Fin de partie
                                winner = current_player  # Joueur courant gagne

                            # Changer de joueur
                            current_player = adversaire  # Tour passe à l'adversaire

                        selected_piece = None  # Désélectionne la pièce après coup

                    else:  # Si aucune pièce n'est sélectionnée
                        piece = BOARD[row][col]  # Récupère la pièce cliquée
                        if piece != " " and piece.isupper() == (current_player == 'white'):  # Vérifie que la pièce appartient au joueur
                            selected_piece = (row, col)  # Sélectionne la pièce

    except Exception as e:  # Gestion des erreurs
        print(f"Erreur: {e}")  # Affiche l'erreur
        import traceback  # Module de debug
        traceback.print_exc()  # Affiche la trace complète

    pygame.quit()  # Ferme pygame proprement

if __name__ == "__main__":  # Point d'entrée du programme
    main()  # Lance le jeu