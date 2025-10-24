#!/usr/bin/env python3
"""
Rush Hour Puzzle Solver
Programme principal pour résoudre et visualiser le puzzle Rush Hour
"""

import time
from rush_hour_puzzle import RushHourPuzzle
from node import Node
from search_algorithms import SearchAlgorithms, heuristic_h1, heuristic_h2, heuristic_h3
from game_interface import RushHourGUI

def solve_puzzle(csv_file, algorithm='BFS', heuristic=None):
    """
    Résout un puzzle Rush Hour avec l'algorithme spécifié
    
    Args:
        csv_file: Chemin vers le fichier CSV du puzzle
        algorithm: 'BFS' ou 'ASTAR'
        heuristic: Fonction heuristique (pour A* uniquement)
    
    Returns:
        Tuple (solution_node, stats, execution_time)
    """
    print(f"\n{'='*60}")
    print(f"Résolution du puzzle: {csv_file}")
    print(f"Algorithme: {algorithm}")
    if heuristic:
        print(f"Heuristique: {heuristic.__name__}")
    print(f"{'='*60}\n")
    
    # Charger le puzzle
    initial_state = RushHourPuzzle(csv_file)
    print("État initial:")
    initial_state.display()
    
    # Résoudre
    start_time = time.time()
    
    if algorithm == 'BFS':
        solution_node, stats = SearchAlgorithms.BFS(initial_state)
    elif algorithm == 'ASTAR':
        if heuristic is None:
            heuristic = heuristic_h1
        solution_node, stats = SearchAlgorithms.AStar(initial_state, heuristic)
    else:
        print(f"Algorithme inconnu: {algorithm}")
        return None, None, 0
    
    execution_time = time.time() - start_time
    
    # Afficher les résultats
    print(f"\n{'='*60}")
    if solution_node:
        print("✓ SOLUTION TROUVÉE!")
        print(f"{'='*60}")
        print(f"Coût de la solution: {solution_node.g} mouvements")
        print(f"Nœuds explorés: {stats['nodes_explored']}")
        print(f"Taille maximale de la frontière: {stats['max_queue_size']}")
        print(f"Temps d'exécution: {execution_time:.3f} secondes")
        print(f"\nSéquence de mouvements:")
        solution = solution_node.getSolution()
        for i, (direction, vehicle) in enumerate(solution, 1):
            print(f"  {i}. Déplacer {vehicle} vers {direction}")
        print(f"{'='*60}\n")
    else:
        print("✗ AUCUNE SOLUTION TROUVÉE")
        print(f"{'='*60}")
        print(f"Nœuds explorés: {stats['nodes_explored']}")
        print(f"Temps d'exécution: {execution_time:.3f} secondes")
        print(f"{'='*60}\n")
    
    return solution_node, stats, execution_time

def test_single_puzzle(csv_file):
    """
    Teste un puzzle avec tous les algorithmes
    """
    results = []
    
    # BFS
    solution, stats, exec_time = solve_puzzle(csv_file, 'BFS')
    results.append({
        'algorithm': 'BFS',
        'solution_node': solution,
        'stats': stats,
        'time': exec_time
    })
    
    # A* avec h1
    solution, stats, exec_time = solve_puzzle(csv_file, 'ASTAR', heuristic_h1)
    results.append({
        'algorithm': 'A* (h1)',
        'solution_node': solution,
        'stats': stats,
        'time': exec_time
    })
    
    # A* avec h2
    solution, stats, exec_time = solve_puzzle(csv_file, 'ASTAR', heuristic_h2)
    results.append({
        'algorithm': 'A* (h2)',
        'solution_node': solution,
        'stats': stats,
        'time': exec_time
    })
    
    # A* avec h3
    solution, stats, exec_time = solve_puzzle(csv_file, 'ASTAR', heuristic_h3)
    results.append({
        'algorithm': 'A* (h3)',
        'solution_node': solution,
        'stats': stats,
        'time': exec_time
    })
    
    return results

def main():
    """
    Point d'entrée principal du programme
    """
    print("\n" + "="*60)
    print("RUSH HOUR PUZZLE SOLVER")
    print("="*60)
    
    # Menu principal
    print("\nChoisissez une option:")
    print("1. Résoudre un puzzle avec un algorithme spécifique")
    print("2. Comparer tous les algorithmes sur un puzzle")
    print("3. Tester les exemples fournis")
    print("4. Quitter")
    
    choice = input("\nVotre choix (1-4): ").strip()
    
    if choice == '1':
        # Résolution simple
        csv_file = input("Entrez le chemin du fichier CSV: ").strip()
        
        print("\nAlgorithme:")
        print("1. BFS")
        print("2. A* avec h1")
        print("3. A* avec h2")
        print("4. A* avec h3")
        algo_choice = input("Votre choix (1-4): ").strip()
        
        if algo_choice == '1':
            solution, stats, _ = solve_puzzle(csv_file, 'BFS')
            algo_name = 'BFS'
        elif algo_choice == '2':
            solution, stats, _ = solve_puzzle(csv_file, 'ASTAR', heuristic_h1)
            algo_name = 'A* (h1)'
        elif algo_choice == '3':
            solution, stats, _ = solve_puzzle(csv_file, 'ASTAR', heuristic_h2)
            algo_name = 'A* (h2)'
        elif algo_choice == '4':
            solution, stats, _ = solve_puzzle(csv_file, 'ASTAR', heuristic_h3)
            algo_name = 'A* (h3)'
        else:
            print("Choix invalide!")
            return
        
        if solution:
            # Visualiser la solution
            visualize = input("\nVoulez-vous visualiser la solution? (o/n): ").strip().lower()
            if visualize == 'o':
                gui = RushHourGUI()
                gui.animate_solution(solution, algo_name, stats, delay=800)
    
    elif choice == '2':
        # Comparaison des algorithmes
        csv_file = input("Entrez le chemin du fichier CSV: ").strip()
        results = test_single_puzzle(csv_file)
        
        # Afficher la comparaison
        print("\n" + "="*60)
        print("COMPARAISON DES ALGORITHMES")
        print("="*60)
        print(f"{'Algorithme':<15} {'Coût':<10} {'Nœuds':<15} {'Temps (s)':<12}")
        print("-"*60)
        for result in results:
            if result['solution_node']:
                print(f"{result['algorithm']:<15} "
                      f"{result['solution_node'].g:<10} "
                      f"{result['stats']['nodes_explored']:<15} "
                      f"{result['time']:.3f}")
        print("="*60)
        
        # Visualisation graphique
        visualize = input("\nVoulez-vous voir une comparaison graphique? (o/n): ").strip().lower()
        if visualize == 'o':
            gui = RushHourGUI()
            gui.compare_algorithms(results)
    
    elif choice == '3':
        # Tester les exemples
        print("\nTest des exemples fournis...")
        examples = [
            'puzzles/puzzle1.csv',
            'puzzles/puzzle2.csv',
            'puzzles/puzzle3.csv'
        ]
        
        for example in examples:
            try:
                print(f"\n{'='*60}")
                print(f"Test de {example}")
                print(f"{'='*60}")
                results = test_single_puzzle(example)
                
                # Visualiser le meilleur résultat (A* h3)
                if results[-1]['solution_node']:
                    visualize = input(f"\nVisualiser la solution pour {example}? (o/n): ").strip().lower()
                    if visualize == 'o':
                        gui = RushHourGUI()
                        gui.animate_solution(
                            results[-1]['solution_node'],
                            results[-1]['algorithm'],
                            results[-1]['stats'],
                            delay=600
                        )
            except FileNotFoundError:
                print(f"Fichier non trouvé: {example}")
            except Exception as e:
                print(f"Erreur lors du traitement de {example}: {e}")
    
    elif choice == '4':
        print("\nAu revoir!")
        return
    
    else:
        print("Choix invalide!")

if __name__ == "__main__":
    main()