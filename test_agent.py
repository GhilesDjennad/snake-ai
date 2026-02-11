from ai.q_learning import QLearningAgent

agent = QLearningAgent(epsilon=0.0)  # exploitation pure
s = 5
print("Q(s) =", agent._q(s))
a = agent.choose_action(s)
print("action =", a)
agent.update(state=s, action=a, reward=1.0, next_state=6, done=False)
print("Q(s) après update =", agent._q(s))
