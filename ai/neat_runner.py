# ai/neat_runner.py
import os, random, neat, pygame
from ai.obs import make_observation
from game import Game
from config import *
from ai.watch_reporter import WatchBestReporter

def run_episode_with_net(net, seconds=60.0, render=False, seed=42):

    random.seed(seed)
    if not render:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

    g = Game()
    g.set_ai_mode(True)

    t = 0.0
    fitness = 0.0
    last_hp = g.player.hp
    last_hit_t = -999.0

    while t < seconds and g.player.is_alive():
        dt = g.clock.tick(60) / 1000.0 if render else 1.0 / 60.0
        if render:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return max(0.0, fitness)

        g.time += dt
        # 2) action du réseau
        obs = make_observation(g.player, g.enemies)
        out = net.activate(obs)
        ax = max(-1.0, min(1.0, out[0]))
        ay = max(-1.0, min(1.0, out[1]))
        g.set_ai_action(ax, ay)

        # 3) avancer le jeu
        g.update_spawning(dt)
        g.update_game_objects(dt)
        if render:
            g.render()

        # 4) fitness
        fitness += dt
        # centre bonus (lisse)
        half_h = GAME_BOX.height * 0.5
        half_w = GAME_BOX.width * 0.5
        dy = abs(g.player.position.y - GAME_BOX.centery)
        dx = abs(g.player.position.x - GAME_BOX.centerx)
        min_to_wall = min(half_h - dy, half_w - dx)
        norm = min_to_wall / min(half_h, half_w)  # 0..1
        fitness += 0.12 * norm * dt  # CENTER_K

        # variance verticale douce
        hist = getattr(g, "_y_hist", None) or []
        g._y_hist = hist
        hist.append(g.player.position.y)
        if len(hist) > 30:
            hist.pop(0)
        if len(hist) == 30:
            y_span = (max(hist) - min(hist)) / GAME_BOX.height
            fitness += 0.05 * y_span * dt  # VAR_K

        # anti-mur par seconde
        WALL_SAFE = 24.0
        near = max(0.0, (WALL_SAFE - min_to_wall) / WALL_SAFE)  # 0..1
        fitness -= 0.6 * near * dt  # WALL_PEN_PER_S

        # anti-camping persistant via EMA
        alpha = min(1.0, dt * 2.0)
        g._near_ema = (1 - alpha) * getattr(g, "_near_ema", 0.0) + alpha * near
        fitness -= 0.4 * g._near_ema * dt  # STICK_K

        # --- Malus sur coup pris ----
        HIT_PENALTY = 3.0
        BURST_WINDOW = 1.2
        BURST_MAX_MULT = 1.8

        if g.player.hp < last_hp:
            hits = last_hp - g.player.hp
            dt_since = t - last_hit_t
            burst_mult = 1.0 + max(0.0, (BURST_WINDOW - dt_since) / BURST_WINDOW) * (
                BURST_MAX_MULT - 1.0
            )
            fitness -= HIT_PENALTY * hits * burst_mult
            last_hp = g.player.hp
            last_hit_t = t
        t += dt

    return max(0.0, fitness)

def eval_genomes(genomes, config):
    seeds = (1, 2, 3, 4)
    for _, genome in genomes:
        net = neat.nn.FeedForwardNetwork.create(genome, config)
        scores = [run_episode_with_net(net, seconds=40.0, render=False, seed=s)
                  for s in seeds]
        genome.fitness = sum(scores) / len(scores)

def train_neat(config_path, generations=50, ckpt_patch="", watch_every=5, watch_seconds=12):
    if ckpt_patch != "":
        pop = neat.Checkpointer.restore_checkpoint(ckpt_patch)
        print(f"[NEAT] Reprise depuis {ckpt_patch}")
    else:
        cfg = neat.Config(
            neat.DefaultGenome,
            neat.DefaultReproduction,
            neat.DefaultSpeciesSet,
            neat.DefaultStagnation,
            config_path,
        )
        pop = neat.Population(cfg)

    pop.add_reporter(neat.StdOutReporter(True))
    pop.add_reporter(neat.StatisticsReporter())
    pop.add_reporter(
        neat.Checkpointer(
            generation_interval=10,
            filename_prefix="ai/ckpt/neat-ckpt-",
        )
    )
    if watch_every:
        pop.add_reporter(WatchBestReporter(run_episode_with_net, every=watch_every, seconds=watch_seconds))


    winner = pop.run(eval_genomes, generations)
    return winner
