from django.urls import path
from .views import (
    stream_mjpeg,
    control_mode, control_target, control_clear_target, control_ai,
    game_start, game_stop, game_state,scores_list_create, scores_top
)

urlpatterns = [
    path("stream/mjpeg/", stream_mjpeg, name="stream_mjpeg"),
    path("control/mode/", control_mode),
    path("control/target/", control_target),
    path("control/clear_target/", control_clear_target),
    path("control/ai/", control_ai),
    path("game/start/", game_start),
    path("game/stop/", game_stop),
    path("game/state/", game_state),
    path('api/scores/', scores_list_create),
    path('api/scores/top/', scores_top),
]
