from game.environment import Environment
from ai.q_learning import QLearningAgent

def train():
    # 1. Initialisation
    env = Environment()
    agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0)
    
    # Paramètres d'entraînement
    max_episodes = 10000  # Maximum, mais peut s'arrêter avant
    save_every = 1000
    
    # Paramètres de réduction d'epsilon
    epsilon_decay = 0.997
    min_epsilon = 0.01
    
    # Paramètres de convergence
    scores_history = []
    window_size = 100  # Calculer la moyenne sur 100 épisodes
    best_avg_score = 0
    patience = 2000  # Arrêter si pas d'amélioration pendant 2000 épisodes
    episodes_without_improvement = 0
    improvement_threshold = 0.5  # Amélioration minimale requise

    print("="*60)
    print("ENTRAÎNEMENT DU SNAKE Q-LEARNING")
    print("="*60)
    print(f"Maximum d'épisodes : {max_episodes}")
    print(f"Arrêt automatique si convergence détectée")
    print(f"Patience : {patience} épisodes sans amélioration\n")

    for episode in range(1, max_episodes + 1):
        env.reset()
        env.started = True
        
        state = agent.get_state(env.snake, env.food, env.walls)
        total_reward = 0
        
        while not env.done:
            action_idx = agent.choose_action(state, env.snake)
            reward = env.step_rl(action_idx)
            next_state = agent.get_state(env.snake, env.food, env.walls)
            agent.update(state, action_idx, reward, next_state)
            state = next_state
            total_reward += reward

        # Réduction de l'exploration
        if agent.epsilon > min_epsilon:
            agent.epsilon *= epsilon_decay
        
        # Mettre à jour l'historique des scores
        scores_history.append(env.score)
        if len(scores_history) > window_size:
            scores_history.pop(0)
        
        # Calculer le score moyen
        avg_score = sum(scores_history) / len(scores_history) if scores_history else 0
        
        # Vérifier l'amélioration
        if avg_score > best_avg_score + improvement_threshold:
            best_avg_score = avg_score
            episodes_without_improvement = 0
            print(f"Nouvelle meilleure moyenne : {best_avg_score:.2f} (épisode {episode})")
        else:
            episodes_without_improvement += 1

        # Affichage tous les 100 épisodes
        if episode % 100 == 0:
            print(f"Épisode: {episode:5d}/{max_episodes} | "
                  f"Score moyen: {avg_score:5.2f} | "
                  f"Epsilon: {agent.epsilon:.3f} | "
                  f"Sans amélioration: {episodes_without_improvement:4d}")

        # Sauvegarde régulière
        if episode % save_every == 0:
            agent.save_q_table(f"snake_model_ep{episode}.pkl")
            print(f"Sauvegarde : snake_model_ep{episode}.pkl")
        
        # ARRÊT AUTOMATIQUE SI CONVERGENCE
        if len(scores_history) == window_size and episodes_without_improvement >= patience:
            print("\n" + "="*60)
            print("CONVERGENCE DÉTECTÉE - ARRÊT AUTOMATIQUE")
            print("="*60)
            print(f"Épisode final         : {episode}")
            print(f"Score moyen final     : {avg_score:.2f}")
            print(f"Meilleur score moyen  : {best_avg_score:.2f}")
            print(f"Epsilon final         : {agent.epsilon:.3f}")
            print(f"Sans amélioration     : {episodes_without_improvement} épisodes")
            print(f"États dans Q-table    : {len(agent.q_table)}")
            print("="*60)
            break

    # Si on atteint le maximum sans convergence
    if episode == max_episodes:
        print("\n" + "="*60)
        print("MAXIMUM D'ÉPISODES ATTEINT")
        print("="*60)
        print(f"Épisodes complétés    : {max_episodes}")
        print(f"Score moyen final     : {avg_score:.2f}")
        print(f"Meilleur score moyen  : {best_avg_score:.2f}")
        print(f"Epsilon final         : {agent.epsilon:.3f}")
        print(f"États dans Q-table    : {len(agent.q_table)}")
        print("="*60)

    # Sauvegarde finale
    agent.save_q_table("snake_model_final.pkl")
    print("\nModèle final sauvegardé : snake_model_final.pkl")
    print("Entraînement terminé !\n")

if __name__ == "__main__":
    train()