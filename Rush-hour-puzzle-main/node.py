#!/usr/bin/env python3
"""
Node - Représentation d'un nœud dans l'arbre de recherche (CONFORME PDF)
"""

class Node:
    """
    Représente un nœud dans l'arbre de recherche
    """
    
    def __init__(self, state, parent=None, action=None, g=0, h=0):
        """
        Initialise un nœud
        
        Args:
            state: État du puzzle (RushHourPuzzle)
            parent: Nœud parent
            action: Action qui a mené à cet état (tuple: (direction, véhicule))
            g: Coût du chemin depuis l'état initial (step cost = 1)
            h: Valeur heuristique
        """
        self.state = state
        self.parent = parent
        self.action = action
        self.g = g  # Coût réel (path cost)
        self.h = h  # Heuristique
        self.f = g + h  # Fonction de fitness pour A*
    
    def getPath(self):
        """
        Retourne une liste/séquence d'états du chemin de l'état initial au but
        
        Returns:
            Liste d'états (RushHourPuzzle) de la racine à ce nœud
        """
        path = []
        current = self
        
        while current is not None:
            path.append(current.state)
            current = current.parent
        
        path.reverse()
        return path
    
    def getSolution(self):
        """
        Retourne une liste/séquence d'actions appliquées pour atteindre le but
        
        Returns:
            Liste de tuples (direction, véhicule) représentant la séquence de mouvements
        """
        solution = []
        current = self
        
        while current.parent is not None:
            solution.append(current.action)
            current = current.parent
        
        solution.reverse()
        return solution
    
    def setF(self, heuristic):
        """
        Calcule la fonction de fitness f basée sur une fonction heuristique h
        
        Args:
            heuristic: Fonction heuristique à appliquer sur l'état
        """
        self.h = heuristic(self.state)
        self.f = self.g + self.h
    
    def __lt__(self, other):
        """
        Comparaison pour la file de priorité (A*)
        Compare d'abord par f, puis par g en cas d'égalité
        """
        if self.f == other.f:
            return self.g > other.g  # Préférer le g plus grand (plus profond)
        return self.f < other.f
    
    def __eq__(self, other):
        """
        Deux nœuds sont égaux s'ils ont le même état
        """
        if not isinstance(other, Node):
            return False
        return self.state == other.state
    
    def __hash__(self):
        """
        Hash du nœud basé sur l'état
        """
        return hash(self.state)