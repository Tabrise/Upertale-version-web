from django.db import models

class Score(models.Model):
    player_name = models.CharField(max_length=50)
    seconds = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-seconds']  # les meilleurs d'abord

    def __str__(self):
        return f"{self.player_name} - {self.seconds:.2f}s"
