import random
import pickle
import os

class QLearningAgent:
    def __init__(self, alpha=0.1, gamma=0.9, epsilon=0.1):
        self.alpha = alpha    # Taux d'apprentissage
        self.gamma = gamma    # Facteur de discount (futur)
        self.epsilon = epsilon # Exploration
        
        # La Q-table sera un dictionnaire : {etat: [Q_gauche, Q_devant, Q_droite]}
        self.q_table = {}

    def get_q_values(self, state):
        # Si l'état n'existe pas, on l'initialise à 0 pour les 3 actions possibles
        if state not in self.q_table:
            self.q_table[state] = [0.0, 0.0, 0.0]
        return self.q_table[state]
    
    def get_state(self, snake, food, walls):
        head_x, head_y = snake.position() #
        dx, dy = snake.get_direction()    #

        # 1. Coordonnées des cases adjacentes
        p_devant = (head_x + dx, head_y + dy)
        p_gauche = (head_x + dy, head_y - dx)
        p_droite = (head_x - dy, head_y + dx)

        # 2. Détection des Dangers (Murs ou Corps)
        # Complète les conditions ci-dessous :
        danger_devant = 1 if (walls.is_wall(p_devant) or p_devant in snake.body) else 0 #
        danger_gauche = 1 if (walls.is_wall(p_gauche) or p_gauche in snake.body) else 0 #
        danger_droite = 1 if (walls.is_wall(p_droite) or p_droite in snake.body) else 0 #

        # 3. Position de la nourriture (déjà préparé ensemble)
        f_pos = food.position() #
        f_left  = 1 if f_pos[0] < head_x else 0
        f_right = 1 if f_pos[0] > head_x else 0
        f_up    = 1 if f_pos[1] < head_y else 0
        f_down  = 1 if f_pos[1] > head_y else 0

        # 4. Calcul de l'ID d'état unique (0 à 127)
        state = (danger_devant * 1 + danger_gauche * 2 + danger_droite * 4 +
                 f_left * 8 + f_right * 16 + f_up * 32 + f_down * 64)
        
        return state
    
    def choose_action(self, state, snake):
        # Logique epsilon-greedy
        if random.random() < self.epsilon:
            # Exploration : on choisir un index au hasard (0, 1, ou 2)
            action_idx = random.randint(0, 2)
        else:
            # Exploitation : on prend l'index qui a la plus grande valeur Q
            q_values = self.get_q_values(state)
            # argmax manuem : trouve l'index (0, 1 ou 2) de la valeur max
            action_idx = q_values.index(max(q_values))
        
        # Conversion de index -> (dx, dy)
        return self.get_move_from_action(action_idx, snake)
    
    def get_move_from_action(self, action_idx, snake):
        dx, dy = snake.get_direction()
        
        # Si action_idx == 1 : on va aller tout droit
        if action_idx == 1:
            return (dx, dy)
        # Si action_idx == 0 : Gauche (Rotation de (dx, dy))
        if action_idx == 0:
            return (dy, -dx) # Attention à l'axe Y selon ton repère
        # Si action_idx == 2 : Droite
        if action_idx == 2:
            return (-dy, dx)
        
    def update(self, state, action_idx, reward, next_state):
        # 1. Récupérer l'ancienne valeur Q(s, a)
        q_values = self.get_q_values(state)
        old_q_value = q_values[action_idx]
    
        # 2. Trouver la meilleure valeur possible pour le prochain état : max Q(s', a')
        next_q_values = self.get_q_values(next_state)
        best_next_q = max(next_q_values)
    
        # 3. Calculer la nouvelle valeur avec l'équation de Bellman
        # [r + gamma * max Q(s', a') - Q(s, a)] est "l'erreur" de prédiction
        new_q_value = old_q_value + self.alpha * (reward + self.gamma * best_next_q - old_q_value)
    
        # 4. Mettre à jour la Q-table
        self.q_table[state][action_idx] = new_q_value
            
    def save_q_table(self, filename):
        if not os.path.exists('models'):
            os.makedirs('models')
        
        path = os.path.join('models', filename)
        with open(path, 'wb') as f:
            pickle.dump(self.q_table, f)
        print(f"--- Modèle sauvegardé avec succès : {path} ---")

    def load_q_table(self, filename):
        path = os.path.join('models', filename)
        if os.path.exists(path):
            with open(path, 'rb') as f:
                self.q_table = pickle.load(f)
            print(f"--- Modèle {filename} chargé ! ---")
        else:
            print(f"--- Aucun modèle trouvé à l'adresse {path}, on part de zéro ---")