# scripts/watch_winner.py
import pickle, neat
import os
from ai.neat_runner import run_episode_with_net

if __name__ == "__main__":
    cfg = neat.Config(
        neat.DefaultGenome, neat.DefaultReproduction,
        neat.DefaultSpeciesSet, neat.DefaultStagnation,
        "ai/neat-config"
    )
    with open("ai/winner.pkl","rb") as f:
        genome = pickle.load(f)
    net = neat.nn.FeedForwardNetwork.create(genome, cfg)
    # Enregistre un GIF de la session
    out_dir = os.path.join("videos")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "winner.gif")
    run_episode_with_net(net, seconds=30.0, render=True, seed=1,
                         record_gif_path=out_path, record_fps=30)