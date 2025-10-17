# scripts/train.py
from ai.neat_runner import train_neat
import pickle, os

if __name__ == "__main__":
    os.makedirs("ai/ckpt", exist_ok=True)
    winner = train_neat("ai/neat-config", generations=30, ckpt_patch="")
    with open("ai/winner.pkl", "wb") as f:
        pickle.dump(winner, f)
    print("Sauvé dans ai/winner.pkl")