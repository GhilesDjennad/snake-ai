import os
from game.environment import Environment
from ai.q_learning import QLearningAgent

def train():
    # 1. Initialisation
    env = Environment()
    agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0) # On commence avec 100% d'exploration
    
    # Paramètres d'entraînement
    total_episodes = 10000
    save_every = 1000 # Sauvegarde intermédiaire tous les 1000 épisodes
    
    # Paramètres de réduction d'epsilon (Epsilon Decay)
    epsilon_decay = 0.997
    min_epsilon = 0.01

    print(f"Début de l'entraînement pour {total_episodes} épisodes...")

    for episode in range(1, total_episodes + 1):
        env.reset()
        env.started = True
        
        # Obtenir l'état initial
        state = agent.get_state(env.snake, env.food, env.walls)
        
        total_reward = 0
        
        while not env.done:
            # A. L'agent choisit une action (index 0, 1 ou 2)
            action_idx = agent.choose_action(state, env.snake)
            
            # B. L'environnement exécute l'action et renvoie la récompense
            reward = env.step_rl(action_idx)
            
            # C. Observer le nouvel état après le mouvement
            next_state = agent.get_state(env.snake, env.food, env.walls)
            
            # D. Mise à jour de la Q-Table (Apprentissage)
            agent.update(state, action_idx, reward, next_state)
            
            # E. Transition vers l'état suivant
            state = next_state
            total_reward += reward

        # Réduction de l'exploration au fil du temps
        if agent.epsilon > min_epsilon:
            agent.epsilon *= epsilon_decay

        # Affichage de la progression
        if episode % 100 == 0:
            print(f"Épisode: {episode}/{total_episodes} | Score: {env.score} | Epsilon: {agent.epsilon:.3f}")

        # Sauvegarde régulière
        if episode % save_every == 0:
            agent.save_q_table(f"snake_model_ep{episode}.pkl")

    # 2. Sauvegarde finale
    print("Entraînement terminé !")
    agent.save_q_table("snake_model_final.pkl")

if __name__ == "__main__":
    train()