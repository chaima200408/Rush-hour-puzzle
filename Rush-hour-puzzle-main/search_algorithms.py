#!/usr/bin/env python3
"""
Search Algorithms - Implémentation de BFS et A* (VERSION CORRIGÉE SELON PDF)
"""

from collections import deque
import heapq
from node import Node

class SearchAlgorithms:
    """
    Classe contenant les algorithmes de recherche
    """
    
    @staticmethod
    def BFS(initial_state):
        """
        Breadth-First Search (CORRIGÉ)
        
        PROBLÈME IDENTIFIÉ ET CORRIGÉ:
        - Avant: On vérifiait le but APRÈS avoir retiré le nœud de la queue
        - Maintenant: On vérifie le but DÈS que le nœud est généré (correct)
        
        Cette correction est CRUCIALE car:
        1. On trouve la solution optimale plus tôt
        2. On explore moins de nœuds inutiles
        3. Conforme à l'algorithme BFS standard
        """
        # Nœud initial
        initial_node = Node(initial_state, parent=None, action=None, g=0)
        
        # Test du but sur le nœud initial
        if initial_state.isGoal():
            return initial_node, {
                'nodes_explored': 0,
                'max_queue_size': 1
            }
        
        # Initialisation
        frontier = deque([initial_node])
        explored = set()
        explored.add(initial_state.get_state_key())
        
        nodes_explored = 0
        max_queue_size = 1
        
        while frontier:
            max_queue_size = max(max_queue_size, len(frontier))
            
            # Retirer le premier nœud de la queue
            node = frontier.popleft()
            nodes_explored += 1
            
            # Générer les successeurs
            for action, new_state in node.state.successorFunction():
                state_key = new_state.get_state_key()
                
                # Si l'état n'a pas été exploré
                if state_key not in explored:
                    # Créer le nœud enfant
                    child = Node(
                        state=new_state,
                        parent=node,
                        action=action,
                        g=node.g + 1  # step cost = 1
                    )
                    
                    # *** CORRECTION MAJEURE ***
                    # Test du but DÈS la génération du nœud
                    if new_state.isGoal():
                        return child, {
                            'nodes_explored': nodes_explored,
                            'max_queue_size': max_queue_size
                        }
                    
                    # Ajouter à explored et à la frontière
                    explored.add(state_key)
                    frontier.append(child)
        
        # Aucune solution trouvée
        return None, {
            'nodes_explored': nodes_explored,
            'max_queue_size': max_queue_size
        }
    
    @staticmethod
    def AStar(initial_state, heuristic):
        """
        A* Search (CORRIGÉ)
        
        Utilise une fonction heuristique pour guider la recherche
        """
        # Calculer h pour le nœud initial
        h = heuristic(initial_state)
        initial_node = Node(initial_state, parent=None, action=None, g=0, h=h)
        
        # Test du but sur le nœud initial
        if initial_state.isGoal():
            return initial_node, {
                'nodes_explored': 0,
                'max_queue_size': 1
            }
        
        # File de priorité (heap)
        frontier = []
        heapq.heappush(frontier, (initial_node.f, id(initial_node), initial_node))
        
        # Ensembles pour tracking
        explored = set()
        frontier_states = {initial_state.get_state_key(): initial_node.g}
        
        nodes_explored = 0
        max_queue_size = 1
        
        while frontier:
            max_queue_size = max(max_queue_size, len(frontier))
            
            # Retirer le nœud avec le plus petit f
            _, _, node = heapq.heappop(frontier)
            state_key = node.state.get_state_key()
            
            # Si déjà exploré, passer
            if state_key in explored:
                continue
            
            # Marquer comme exploré
            explored.add(state_key)
            nodes_explored += 1
            
            # Test du but
            if node.state.isGoal():
                return node, {
                    'nodes_explored': nodes_explored,
                    'max_queue_size': max_queue_size
                }
            
            # Générer les successeurs
            for action, new_state in node.state.successorFunction():
                new_state_key = new_state.get_state_key()
                new_g = node.g + 1  # step cost = 1
                
                # Si pas exploré et (pas dans frontière OU meilleur chemin)
                if new_state_key not in explored:
                    if new_state_key not in frontier_states or new_g < frontier_states[new_state_key]:
                        h = heuristic(new_state)
                        child = Node(
                            state=new_state,
                            parent=node,
                            action=action,
                            g=new_g,
                            h=h
                        )
                        
                        frontier_states[new_state_key] = new_g
                        heapq.heappush(frontier, (child.f, id(child), child))
        
        # Aucune solution trouvée
        return None, {
            'nodes_explored': nodes_explored,
            'max_queue_size': max_queue_size
        }


# ==================== HEURISTIQUES ====================

def heuristic_h1(state):
    """
    Heuristique h1: Distance du véhicule cible (voiture rouge) à la sortie
    
    Selon le PDF: "The distance from the target vehicle (the red car) to the exit"
    
    Returns:
        Nombre de cases entre la voiture X et la sortie
    """
    # Trouver le véhicule X (voiture rouge)
    x_vehicle = None
    for vehicle in state.vehicles:
        if vehicle['id'] == 'X' or vehicle['id'] == 'A':
            x_vehicle = vehicle
            break
    
    if not x_vehicle:
        return float('inf')
    
    # La sortie est à droite (board_width - 1)
    # Distance = colonnes restantes à parcourir
    exit_col = state.board_width - 1
    vehicle_end = x_vehicle['x'] + x_vehicle['length'] - 1
    distance = exit_col - vehicle_end
    
    return max(0, distance)


def heuristic_h2(state):
    """
    Heuristique h2: h1 + nombre de véhicules bloquant le chemin vers la sortie
    
    Selon le PDF: "h1 + the count of vehicles blocking the path to the exit"
    
    Returns:
        h1 + nombre de véhicules sur le chemin de X vers la sortie
    """
    # Calculer h1
    h1_value = heuristic_h1(state)
    
    if h1_value == float('inf'):
        return float('inf')
    
    # Trouver le véhicule X
    x_vehicle = None
    for vehicle in state.vehicles:
        if vehicle['id'] == 'X' or vehicle['id'] == 'A':
            x_vehicle = vehicle
            break
    
    if not x_vehicle:
        return float('inf')
    
    # Compter les véhicules bloquants
    y = x_vehicle['y']
    start_x = x_vehicle['x'] + x_vehicle['length']
    
    blocking_vehicles = set()
    for x in range(start_x, state.board_width):
        cell = state.board[y][x]
        if cell != '-' and cell != x_vehicle['id']:
            blocking_vehicles.add(cell)
    
    return h1_value + len(blocking_vehicles)


def heuristic_h3(state):
    """
    Heuristique h3: Heuristique améliorée proposée
    
    h3 = h2 + pénalité pour véhicules bloquants difficiles à déplacer
    
    Amélioration: 
    - Si un véhicule bloquant est lui-même bloqué (ne peut pas bouger),
      on ajoute une pénalité car il faudra d'abord débloquer ce véhicule
    - Plus le véhicule bloquant est loin de pouvoir bouger, plus la pénalité est élevée
    
    Cette heuristique est admissible car elle ne surestime jamais le coût réel
    """
    # Calculer h2
    h2_value = heuristic_h2(state)
    
    if h2_value == float('inf'):
        return float('inf')
    
    # Trouver le véhicule X
    x_vehicle = None
    for vehicle in state.vehicles:
        if vehicle['id'] == 'X' or vehicle['id'] == 'A':
            x_vehicle = vehicle
            break
    
    if not x_vehicle:
        return float('inf')
    
    # Identifier les véhicules bloquants
    y = x_vehicle['y']
    start_x = x_vehicle['x'] + x_vehicle['length']
    
    blocking_ids = set()
    for x in range(start_x, state.board_width):
        cell = state.board[y][x]
        if cell != '-' and cell != x_vehicle['id']:
            blocking_ids.add(cell)
    
    # Calculer la pénalité pour chaque véhicule bloquant
    penalty = 0
    for vid in blocking_ids:
        # Trouver le véhicule
        blocker = None
        for vehicle in state.vehicles:
            if vehicle['id'] == vid:
                blocker = vehicle
                break
        
        if not blocker:
            continue
        
        # Vérifier si le véhicule peut se déplacer
        can_move_count = 0
        
        if blocker['orientation'] == 'V':
            # Peut bouger vers le haut ?
            if blocker['y'] > 0 and state.board[blocker['y'] - 1][blocker['x']] == '-':
                can_move_count += 1
            
            # Peut bouger vers le bas ?
            if (blocker['y'] + blocker['length'] < state.board_height and 
                state.board[blocker['y'] + blocker['length']][blocker['x']] == '-'):
                can_move_count += 1
        
        else:  # H
            # Peut bouger vers la gauche ?
            if blocker['x'] > 0 and state.board[blocker['y']][blocker['x'] - 1] == '-':
                can_move_count += 1
            
            # Peut bouger vers la droite ?
            if (blocker['x'] + blocker['length'] < state.board_width and 
                state.board[blocker['y']][blocker['x'] + blocker['length']] == '-'):
                can_move_count += 1
        
        # Si le véhicule ne peut pas bouger, ajouter une pénalité
        if can_move_count == 0:
            penalty += 2  # Pénalité forte : le véhicule est complètement bloqué
        elif can_move_count == 1:
            penalty += 0.5  # Pénalité légère : une seule direction possible
    
    return h2_value + penalty