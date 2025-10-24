"""
Rush Hour GUI - Version Pygame
Équivalent du code Tkinter
"""

import pygame
import sys
import time


class RushHourGUI:
    def __init__(self):
        pygame.init()
        self.cell_size = 80
        self.font = pygame.font.SysFont('Arial', 24, bold=True)
        self.info_font = pygame.font.SysFont('Arial', 20)
        self.big_font = pygame.font.SysFont('Arial', 32, bold=True)

        # Couleurs des véhicules
        self.colors = {
            'A': (255, 68, 68),
            'X': (255, 68, 68),
            'B': (68, 68, 255),
            'C': (68, 255, 68),
            'D': (255, 255, 68),
            'E': (255, 68, 255),
            'F': (68, 255, 255),
            'G': (255, 165, 0),
            'H': (128, 0, 128),
            'I': (0, 128, 0),
            'J': (255, 192, 203),
            'K': (165, 42, 42),
            'L': (128, 128, 128),
        }

        self.bg_color = (240, 240, 240)
        self.line_color = (200, 200, 200)
        self.text_color = (0, 0, 0)

    # =====================================================
    # MÉTHODES DE DESSIN DU PLATEAU
    # =====================================================

    def create_board(self, state):
        """Crée la fenêtre et dessine la grille initiale"""
        self.state = state
        width = self.cell_size * state.board_width + 200
        height = self.cell_size * state.board_height + 100

        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Rush Hour Puzzle Solver")

    def draw_grid(self):
        """Dessine la grille du plateau"""
        self.screen.fill(self.bg_color)

        for i in range(self.state.board_height + 1):
            pygame.draw.line(
                self.screen, self.line_color,
                (0, i * self.cell_size),
                (self.state.board_width * self.cell_size, i * self.cell_size), 1
            )

        for i in range(self.state.board_width + 1):
            pygame.draw.line(
                self.screen, self.line_color,
                (i * self.cell_size, 0),
                (i * self.cell_size, self.state.board_height * self.cell_size), 1
            )

        # Sortie
        exit_y = (self.state.board_height // 2) * self.cell_size + self.cell_size // 2
        arrow_text = self.big_font.render("→", True, (255, 68, 68))
        self.screen.blit(arrow_text, (self.state.board_width * self.cell_size + 30, exit_y - 20))

    def draw_vehicle(self, vehicle):
        """Dessine un véhicule"""
        x, y = vehicle['x'], vehicle['y']
        length, orientation = vehicle['length'], vehicle['orientation']
        color = self.colors.get(vehicle['id'], (136, 136, 136))

        x1 = x * self.cell_size + 5
        y1 = y * self.cell_size + 5

        if orientation == 'H':
            x2 = (x + length) * self.cell_size - 5
            y2 = (y + 1) * self.cell_size - 5
        else:
            x2 = (x + 1) * self.cell_size - 5
            y2 = (y + length) * self.cell_size - 5

        pygame.draw.rect(self.screen, color, (x1, y1, x2 - x1, y2 - y1))
        pygame.draw.rect(self.screen, (50, 50, 50), (x1, y1, x2 - x1, y2 - y1), 3)

        label = self.font.render(vehicle['id'], True, (255, 255, 255))
        label_rect = label.get_rect(center=((x1 + x2) / 2, (y1 + y2) / 2))
        self.screen.blit(label, label_rect)

    def draw_state(self, state):
        """Dessine un état complet"""
        self.draw_grid()
        drawn = set()

        for y in range(state.board_height):
            for x in range(state.board_width):
                cell = state.board[y][x]
                if cell not in ('-', '#') and cell not in drawn:
                    drawn.add(cell)
                    vehicle = next((v for v in state.vehicles if v['id'] == cell), None)
                    if vehicle:
                        self.draw_vehicle(vehicle)

    # =====================================================
    # ANIMATION DE LA SOLUTION
    # =====================================================

    def animate_solution(self, solution_node, algorithm_name, stats, delay=800):
        """Anime la solution étape par étape"""
        if solution_node is None:
            print("Erreur : aucune solution à afficher")
            return

        states = solution_node.getPath()
        solution = solution_node.getSolution()

        self.create_board(states[0])

        clock = pygame.time.Clock()
        running = True
        step = 0
        last_update = time.time()

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            now = time.time()
            if now - last_update >= delay / 1000:
                if step < len(states):
                    self.draw_state(states[step])

                    # Informations à l'écran
                    algo_text = self.info_font.render(f"Algorithme : {algorithm_name}", True, self.text_color)
                    move_text = self.info_font.render(
                        f"Mouvements : {len(solution)} | Nœuds explorés : {stats['nodes_explored']}", True, self.text_color
                    )

                    self.screen.blit(algo_text, (20, self.cell_size * self.state.board_height + 10))
                    self.screen.blit(move_text, (20, self.cell_size * self.state.board_height + 40))

                    if step > 0:
                        direction, vehicle = solution[step - 1]
                        move_label = self.info_font.render(
                            f"Mouvement {step}/{len(solution)} : {vehicle} → {direction}",
                            True, (0, 102, 204)
                        )
                        self.screen.blit(move_label, (20, self.cell_size * self.state.board_height + 70))

                    # Effet voiture rouge qui sort
                    red_vehicle = next((v for v in states[step].vehicles if v['id'] == 'X'), None)
                    if red_vehicle and red_vehicle['x'] + red_vehicle['length'] >= states[step].board_width:
                        emoji = self.big_font.render("🚗💨", True, (255, 0, 0))
                        self.screen.blit(emoji, (self.cell_size * states[step].board_width + 20,
                                                 (red_vehicle['y'] + 0.3) * self.cell_size))

                    pygame.display.flip()
                    last_update = now
                    step += 1
                else:
                    # Fin de l'animation
                    done_text = self.big_font.render("✓ Solution complète !", True, (0, 170, 0))
                    self.screen.blit(done_text, (50, self.cell_size * self.state.board_height + 70))
                    pygame.display.flip()

            clock.tick(60)


# =====================================================
# UTILISATION (Exemple)
# =====================================================

