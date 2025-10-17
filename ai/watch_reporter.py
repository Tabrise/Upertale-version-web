import neat

class WatchBestReporter(neat.reporting.BaseReporter):
    def __init__(self, runner, every=5, seconds=12, seed=1):
        self.runner = runner
        self.every = every
        self.seconds = seconds
        self.seed = seed
        self.g = 0

    def post_evaluate(self, config, population, species, best_genome):
        self.g += 1
        if self.g % self.every != 0:
            return
        net = neat.nn.FeedForwardNetwork.create(best_genome, config)
        self.runner(net, seconds=self.seconds, render=True, seed=self.seed)
