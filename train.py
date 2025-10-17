# train.py
from ai.neat_runner import train_neat
from ai.watch_reporter import WatchBestReporter

if __name__ == "__main__":
    winner = train_neat("ai/neat-config", generations=50,ckpt_patch="./ai/ckpt/neat-ckpt-150")
    
    import pickle
    with open("ai/winner.pkl", "wb") as f:
        pickle.dump(winner, f)
    print("Sauvé dans ai/winner.pkl")