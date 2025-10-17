from upertale.game import Game
import argparse, os

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Jouer et (optionnel) enregistrer un GIF.")
    parser.add_argument("--record-gif", dest="record_gif", type=str, default=None,
                        help="Chemin de sortie du GIF (ex: videos/run.gif)")
    parser.add_argument("--fps", dest="fps", type=int, default=30,
                        help="Framerate du GIF enregistré")
    args = parser.parse_args()

    if args.record_gif:
        out_dir = os.path.dirname(args.record_gif)
        if out_dir and not os.path.isdir(out_dir):
            os.makedirs(out_dir, exist_ok=True)

    Game().run(record_gif_path=args.record_gif, record_fps=args.fps)