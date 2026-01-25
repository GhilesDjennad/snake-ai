class Node:
    def __init__(self, position, parent=None):
        self.position = position  # (x, y)
        self.parent = parent

        self.g = 0  # coût depuis le départ
        self.h = 0  # heuristique (distance à la cible)
        self.f = 0  # g + h

    def __eq__(self, other):
        return self.position == other.position


def manhattan(pos1, pos2):
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


def astar(start, goal, grid_size, blocked):
    start_node = Node(start)
    goal_node = Node(goal)

    open_list = [start_node]
    closed_set = set()

    while open_list:
        # On choisit le nœud avec le plus petit f
        current_node = min(open_list, key=lambda n: n.f)
        open_list.remove(current_node)
        closed_set.add(current_node.position)

        # Si on atteint l'objectif, on reconstruit le chemin
        if current_node == goal_node:
            path = []
            while current_node:
                path.append(current_node.position)
                current_node = current_node.parent
            return path[::-1]  # inverse pour avoir start -> goal

        # Générer les voisins (haut, bas, gauche, droite)
        x, y = current_node.position
        neighbors = [
            (x, y - 1),
            (x, y + 1),
            (x - 1, y),
            (x + 1, y)
        ]

        for pos in neighbors:
            # Si hors de la grille
            if pos[0] < 0 or pos[0] >= grid_size or pos[1] < 0 or pos[1] >= grid_size:
                continue

            # Si la case est bloquée
            if pos in blocked:
                continue

            # Si déjà exploré
            if pos in closed_set:
                continue

            # Créer un nouveau nœud
            neighbor = Node(pos, current_node)

            # Calculer g, h, f
            neighbor.g = current_node.g + 1
            neighbor.h = manhattan(pos, goal)
            neighbor.f = neighbor.g + neighbor.h

            # Si un nœud identique existe déjà dans open_list
            existing = next((n for n in open_list if n == neighbor), None)

            # Si on a déjà un chemin plus court vers ce nœud, on ignore
            if existing and neighbor.g >= existing.g:
                continue

            open_list.append(neighbor)

    # Aucun chemin trouvé
    return None
