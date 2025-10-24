#!/usr/bin/env python3
"""
Rush Hour Puzzle - Représentation de l'état du jeu (VERSION CORRIGÉE SELON PDF)
"""

import csv
import copy

class RushHourPuzzle:
    """
    Représente un état du puzzle Rush Hour
    Conforme aux spécifications du PDF
    """
    
    def __init__(self, csv_file=None, board=None, vehicles=None, walls=None, board_width=6, board_height=6):
        """
        Initialise le puzzle soit depuis un fichier CSV, soit depuis un état existant
        
        Args:
            csv_file: Chemin vers le fichier CSV
            board: Matrice existante (pour les états successeurs)
            vehicles: Liste des véhicules (pour les états successeurs)
            walls: Liste des murs (pour les états successeurs)
            board_width: Largeur de la grille
            board_height: Hauteur de la grille
        """
        self.board_width = board_width
        self.board_height = board_height
        
        if csv_file:
            self.setVehicles(csv_file)
            self.setBoard()
        elif vehicles is not None:  # ✅ Plus besoin de board ici
            self.vehicles = vehicles
            self.walls = walls if walls else []
            if board is not None:
                self.board = board
            # Si board est None, il sera créé par setBoard() plus tard
        else:
            raise ValueError("Vous devez fournir soit un csv_file, soit vehicles")
    
    def setVehicles(self, csv_file):
        """
        Génère la liste des véhicules depuis le fichier CSV
        Format CSV: 
        - Ligne 1: largeur,hauteur
        - Lignes suivantes: id,x,y,orientation,longueur OU #,x,y (pour les murs)
        """
        self.vehicles = []
        self.walls = []
        
        try:
            with open(csv_file, 'r') as f:
                reader = csv.reader(f)
                
                # Lire la première ligne pour les dimensions
                first_line = next(reader)
                if len(first_line) >= 2:
                    self.board_width = int(first_line[0].strip())
                    self.board_height = int(first_line[1].strip())
                
                # Lire les véhicules et murs
                for row in reader:
                    if len(row) < 3:
                        continue
                    
                    vehicle_id = row[0].strip()
                    
                    # Murs (commençant par #)
                    if vehicle_id.startswith('#'):
                        x = int(row[1].strip())
                        y = int(row[2].strip())
                        self.walls.append({'x': x, 'y': y})
                    else:
                        # Véhicules
                        if len(row) >= 5:
                            x = int(row[1].strip())
                            y = int(row[2].strip())
                            orientation = row[3].strip().upper()
                            length = int(row[4].strip())
                            
                            self.vehicles.append({
                                'id': vehicle_id,
                                'x': x,
                                'y': y,
                                'orientation': orientation,
                                'length': length
                            })
        
        except FileNotFoundError:
            print(f"Erreur: Fichier {csv_file} non trouvé")
            raise
        except Exception as e:
            print(f"Erreur lors du chargement du fichier: {e}")
            raise
    
    def setBoard(self):
        """
        Génère la grille de jeu depuis la liste des véhicules et murs
        """
        # Initialiser la grille avec des espaces vides
        self.board = [['-' for _ in range(self.board_width)] for _ in range(self.board_height)]
        
        # Placer les murs
        for wall in self.walls:
            if 0 <= wall['y'] < self.board_height and 0 <= wall['x'] < self.board_width:
                self.board[wall['y']][wall['x']] = '#'
        
        # Placer les véhicules
        for vehicle in self.vehicles:
            vid = vehicle['id']
            x = vehicle['x']
            y = vehicle['y']
            orientation = vehicle['orientation']
            length = vehicle['length']
            
            if orientation == 'H':
                for i in range(length):
                    if 0 <= y < self.board_height and 0 <= x + i < self.board_width:
                        self.board[y][x + i] = vid
            else:  # V
                for i in range(length):
                    if 0 <= y + i < self.board_height and 0 <= x < self.board_width:
                        self.board[y + i][x] = vid
    
    def isGoal(self):
        """
        Vérifie si l'état est un état but
        But: la voiture rouge 'X' est à la position (board_width-2, board_height//2-1)
        """
        # Trouver le véhicule X
        x_vehicle = None
        for vehicle in self.vehicles:
            if vehicle['id'] == 'X' or vehicle['id'] == 'A':
                x_vehicle = vehicle
                break
        
        if not x_vehicle:
            return False
        
        # Position de sortie selon le PDF
        exit_x = self.board_width - 2
        exit_y = self.board_height // 2 - 1
        
        # Vérifier si X est à la position de sortie
        # La voiture doit être horizontale et à la bonne position
        return (x_vehicle['orientation'] == 'H' and 
                x_vehicle['x'] == exit_x and 
                x_vehicle['y'] == exit_y)
    
    def successorFunction(self):
        """
        Génère tous les successeurs possibles (action, état_successeur)
        
        Returns:
            Liste de tuples (action, nouvel_état)
            où action = (id_véhicule, direction)
        """
        successors = []
        
        for vehicle in self.vehicles:
            vid = vehicle['id']
            x = vehicle['x']
            y = vehicle['y']
            orientation = vehicle['orientation']
            length = vehicle['length']
            
            if orientation == 'H':
                # Essayer de déplacer à gauche
                if x > 0 and self.board[y][x - 1] == '-':
                    new_state = self._move_vehicle(vid, 'LEFT')
                    successors.append((('LEFT', vid), new_state))
                
                # Essayer de déplacer à droite
                if x + length < self.board_width and self.board[y][x + length] == '-':
                    new_state = self._move_vehicle(vid, 'RIGHT')
                    successors.append((('RIGHT', vid), new_state))
            
            else:  # V
                # Essayer de déplacer vers le haut
                if y > 0 and self.board[y - 1][x] == '-':
                    new_state = self._move_vehicle(vid, 'UP')
                    successors.append((('UP', vid), new_state))
                
                # Essayer de déplacer vers le bas
                if y + length < self.board_height and self.board[y + length][x] == '-':
                    new_state = self._move_vehicle(vid, 'DOWN')
                    successors.append((('DOWN', vid), new_state))
        
        return successors
    
    def _move_vehicle(self, vehicle_id, direction):
        """
        Crée un nouvel état avec le véhicule déplacé
        """
        # Copier les véhicules
        new_vehicles = copy.deepcopy(self.vehicles)
        
        # Trouver et déplacer le véhicule
        for vehicle in new_vehicles:
            if vehicle['id'] == vehicle_id:
                if direction == 'LEFT':
                    vehicle['x'] -= 1
                elif direction == 'RIGHT':
                    vehicle['x'] += 1
                elif direction == 'UP':
                    vehicle['y'] -= 1
                elif direction == 'DOWN':
                    vehicle['y'] += 1
                break
        
        # Créer le nouvel état (maintenant vehicles suffit)
        new_state = RushHourPuzzle(
            vehicles=new_vehicles,
            walls=copy.deepcopy(self.walls),
            board_width=self.board_width,
            board_height=self.board_height
        )
        new_state.setBoard()
        
        return new_state
    
    def get_state_key(self):
        """
        Retourne une clé unique pour cet état (pour éviter les doublons)
        """
        state_str = ""
        for vehicle in sorted(self.vehicles, key=lambda v: v['id']):
            state_str += f"{vehicle['id']}:{vehicle['x']},{vehicle['y']};"
        return state_str
    
    def display(self):
        """
        Affiche la grille du puzzle
        """
        print("  " + " ".join(str(i) for i in range(self.board_width)))
        for i, row in enumerate(self.board):
            print(f"{i} " + " ".join(row))
        print()
    
    def __eq__(self, other):
        """
        Compare deux états
        """
        if not isinstance(other, RushHourPuzzle):
            return False
        return self.get_state_key() == other.get_state_key()
    
    def __hash__(self):
        """
        Hash de l'état pour utilisation dans les ensembles
        """
        return hash(self.get_state_key())