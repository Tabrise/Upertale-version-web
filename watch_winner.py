# watch_winner.py
import pickle, neat
from ai.neat_runner import run_episode_with_net

cfg_path = "ai/neat-config"
with open("ai/winner.pkl", "rb") as f:
    genome = pickle.load(f)

import neat
cfg = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                  neat.DefaultSpeciesSet, neat.DefaultStagnation, cfg_path)
net = neat.nn.FeedForwardNetwork.create(genome, cfg)
score = run_episode_with_net(net, seconds=25.0, render=True, seed=7)
print("Score:", score)