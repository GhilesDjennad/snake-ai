"""
Implémentation de l'algorithme de recherche de chemin A* (A-star) sur une grille 2D.

Ce module est utilisé pour trouver un chemin optimal entre une position de départ et une
position d'arrivée dans une grille carrée, en évitant des cases bloquées (murs/obstacles).

Principe (rappel) :
- Chaque nœud représente une case (x, y).
- A* combine :
    - g(n) : coût réel depuis le départ jusqu'au nœud n
    - h(n) : heuristique (estimation) du coût restant jusqu'à l'objectif
    - f(n) = g(n) + h(n) : score total utilisé pour choisir le prochain nœud à explorer

Hypothèses / contraintes :
- Mouvement en 4 directions (haut, bas, gauche, droite).
- Chaque déplacement coûte 1.
- Grille carrée : x et y dans [0, grid_size - 1].
- blocked est un ensemble (ou liste) de positions (x, y) interdites.

Retour :
- Liste de positions [(x1,y1), (x2,y2), ...] de start à goal incluse, si un chemin existe.
- None si aucun chemin n'est possible.

Exemple d'utilisation :
    path = astar(
        start=(0, 0),
        goal=(4, 4),
        grid_size=5,
        blocked={(1, 0), (1, 1)}
    )
"""

from __future__ import annotations

from typing import Iterable, List, Optional, Sequence, Set, Tuple

Position = Tuple[int, int]

class Node:
    """
    Représente un nœud dans l'arbre de recherche A*.

    Attributes
    ----------
    position : (int, int)
        Coordonnées (x, y) du nœud dans la grille.
    parent : Node | None
        Référence vers le nœud parent (permet de reconstruire le chemin).
    g : int
        Coût réel depuis le départ (start) jusqu'à ce nœud.
    h : int
        Heuristique (estimation) du coût restant jusqu'à l'objectif (goal).
    f : int
        Score total : f = g + h.
    """

    def __init__(self, position: Position, parent: Optional["Node"] = None):
        self.position: Position = position
        self.parent: Optional["Node"] = parent

        # Coûts utilisés par A*
        self.g: int = 0  # coût depuis le départ
        self.h: int = 0  # heuristique (distance à la cible)
        self.f: int = 0  # g + h

    def __eq__(self, other: object) -> bool:
        """
        Deux nœuds sont considérés identiques si leur position est identique.

        Notes
        -----
        On compare ici uniquement la position, pas les coûts g/h/f.
        Cela permet de détecter un "même état" déjà présent dans open_list.
        """
        if not isinstance(other, Node):
            return False
        return self.position == other.position

    def __repr__(self) -> str:
        """Représentation utile pour le debug."""
        return f"Node(pos={self.position}, g={self.g}, h={self.h}, f={self.f})"


def manhattan(pos1: Position, pos2: Position) -> int:
    """
    Distance de Manhattan entre deux positions.

    Parameters
    ----------
    pos1, pos2 : (int, int)
        Coordonnées (x, y).

    Returns
    -------
    int
        |x1-x2| + |y1-y2|

    Pourquoi Manhattan ?
    --------------------
    - Adaptée aux déplacements en 4 directions (pas de diagonales).
    - Elle est admissible (ne surestime pas) si chaque mouvement coûte 1,
      donc A* reste optimal.
    """
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


def astar(
    start: Position,
    goal: Position,
    grid_size: int,
    blocked: Iterable[Position],
) -> Optional[List[Position]]:
    """
    Trouve un chemin optimal entre start et goal avec l'algorithme A*.

    Parameters
    ----------
    start : (int, int)
        Position de départ (x, y).
    goal : (int, int)
        Position d'arrivée (x, y).
    grid_size : int
        Taille de la grille carrée (N). Les positions valides sont 0..N-1.
    blocked : Iterable[(int, int)]
        Ensemble/liste des cases interdites (murs/obstacles).
        Pour de meilleures performances, passer un `set` est recommandé.

    Returns
    -------
    list[(int, int)] | None
        - Une liste de positions du chemin (start -> goal), si trouvé.
        - None si aucun chemin n'existe.

    Détails d'implémentation
    ------------------------
    - open_list : liste des nœuds à explorer (frontière), choisie par min(f).
    - closed_set : ensemble des positions déjà explorées (pour éviter les boucles).
    - Voisins : 4 directions (N,S,O,E).
    - Coût mouvement : +1 à chaque étape.

    """
    # Convertir blocked en set pour que "pos in blocked" soit en O(1)
    blocked_set: Set[Position] = set(blocked)

    start_node = Node(start)
    goal_node = Node(goal)

    # open_list contient des Node, closed_set contient des positions (tuple)
    open_list: List[Node] = [start_node]
    closed_set: Set[Position] = set()

    while open_list:
        # 1) On choisit le nœud avec le plus petit f (meilleure priorité)
        current_node = min(open_list, key=lambda n: n.f)
        open_list.remove(current_node)
        closed_set.add(current_node.position)

        # 2) Si on atteint l'objectif, on reconstruit le chemin en remontant les parents
        if current_node == goal_node:
            path: List[Position] = []
            while current_node is not None:
                path.append(current_node.position)
                current_node = current_node.parent
            return path[::-1]  # inverse pour avoir start -> goal

        # 3) Générer les voisins (haut, bas, gauche, droite)
        x, y = current_node.position
        neighbors: Sequence[Position] = (
            (x, y - 1),  # haut
            (x, y + 1),  # bas
            (x - 1, y),  # gauche
            (x + 1, y),  # droite
        )

        for pos in neighbors:
            # 3.1) Ignorer les positions hors de la grille
            if pos[0] < 0 or pos[0] >= grid_size or pos[1] < 0 or pos[1] >= grid_size:
                continue

            # 3.2) Ignorer les cases bloquées
            if pos in blocked_set:
                continue

            # 3.3) Ignorer les positions déjà explorées
            if pos in closed_set:
                continue

            # 3.4) Créer le nœud voisin avec current_node comme parent
            neighbor = Node(pos, current_node)

            # 3.5) Calculer les coûts g/h/f
            neighbor.g = current_node.g + 1
            neighbor.h = manhattan(pos, goal)
            neighbor.f = neighbor.g + neighbor.h

            # 3.6) Si un nœud identique existe déjà dans open_list,
            # on garde le meilleur (celui avec le g le plus petit).
            existing = next((n for n in open_list if n == neighbor), None)
            if existing is not None and neighbor.g >= existing.g:
                continue

            open_list.append(neighbor)

    # Aucun chemin trouvé
    return None
