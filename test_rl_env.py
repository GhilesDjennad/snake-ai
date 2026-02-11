from game.rl_environment import RLEnvironment
from game.settings import GridType
import random

env = RLEnvironment(grid_type=GridType.SIMPLE, max_steps=200)
s = env.reset()
print("state0 =", s)

done = False
total = 0
while not done:
    a = random.randint(0, 2)
    out = env.step(a)
    total += out.reward
    done = out.done

print("done, score =", env.env.score, "total_reward =", total)
