# backend/gameapi/views.py
import json
from django.http import JsonResponse, StreamingHttpResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET, require_http_methods
from .models import Score

from .streaming import GameRunner

# Singleton runner
RUNNER = GameRunner()

def stream_mjpeg(request):
    """Flux MJPEG du jeu."""
    if not RUNNER.running:
        RUNNER.start()
    resp = StreamingHttpResponse(
        RUNNER.mjpeg_generator(),
        content_type='multipart/x-mixed-replace; boundary=frame'
    )
    # anti-cache + CORS dev
    resp["Cache-Control"] = "no-cache, no-store, must-revalidate"
    resp["Pragma"] = "no-cache"
    resp["Expires"] = "0"
    resp["Access-Control-Allow-Origin"] = "*"
    return resp

@csrf_exempt
@require_POST
def control_mode(request):
    """POST {mode: 'human'|'ai'|'remote'}"""
    try:
        payload = json.loads(request.body or "{}")
    except Exception:
        return HttpResponseBadRequest("Invalid JSON")
    mode = payload.get("mode")
    if mode not in ("human", "ai", "remote"):
        return HttpResponseBadRequest("mode must be human|ai|remote")
    RUNNER.set_mode(mode)
    return JsonResponse({"ok": True})

@csrf_exempt
@require_POST
def control_target(request):
    """Contrôle absolu souris : POST {x, y} (pixels du jeu)."""
    try:
        payload = json.loads(request.body or "{}")
        x = float(payload["x"])
        y = float(payload["y"])
    except Exception:
        return HttpResponseBadRequest("x/y required (numbers)")
    RUNNER.set_target(x, y)
    return JsonResponse({"ok": True})

@csrf_exempt
@require_POST
def control_clear_target(request):
    """Relâchement de la souris."""
    RUNNER.clear_target()
    return JsonResponse({"ok": True})

@csrf_exempt
@require_POST
def control_ai(request):
    """Si mode=ai, vecteur d’action : POST {ax, ay}."""
    try:
        payload = json.loads(request.body or "{}")
        ax = float(payload["ax"])
        ay = float(payload["ay"])
    except Exception:
        return HttpResponseBadRequest("ax/ay required (numbers)")
    RUNNER.set_ai(ax, ay)
    return JsonResponse({"ok": True})

@csrf_exempt
@require_POST
def game_start(request):
    if not RUNNER.running:
        RUNNER.start()
    return JsonResponse({"running": RUNNER.running})

@csrf_exempt
@require_POST
def game_stop(request):
    if RUNNER.running:
        RUNNER.stop()
    return JsonResponse({"running": RUNNER.running})

@require_GET
def game_state(request):
    """{running: bool, time: float, hp: int}"""
    return JsonResponse(RUNNER.get_state())

@require_http_methods(["GET", "POST"])
@csrf_exempt
def scores_list_create(request):
    """
    GET  -> liste de tous les scores (JSON)
    POST -> crée un score {player_name, seconds}
    """
    if request.method == "GET":
        qs = Score.objects.all()  # trié par Meta.ordering (-seconds)
        data = [
            {
                "id": s.id,
                "player_name": s.player_name,
                "seconds": s.seconds,
                "created_at": s.created_at.isoformat()
            }
            for s in qs
        ]
        return JsonResponse(data, safe=False)

    # POST
    try:
        payload = json.loads(request.body or "{}")
        name = (payload.get("player_name") or "").strip()
        seconds = float(payload.get("seconds", 0))
    except Exception:
        return HttpResponseBadRequest("Invalid JSON")

    if not name:
        return HttpResponseBadRequest("player_name required")
    if seconds <= 0:
        return HttpResponseBadRequest("seconds must be > 0")

    s = Score.objects.create(player_name=name, seconds=seconds)
    return JsonResponse({
        "id": s.id,
        "player_name": s.player_name,
        "seconds": s.seconds,
        "created_at": s.created_at.isoformat()
    })

@require_http_methods(["GET"])
def scores_top(request):
    """
    GET /api/scores/top/?limit=10
    """
    try:
        limit = int(request.GET.get("limit", 10))
    except Exception:
        limit = 10

    qs = Score.objects.all().order_by("-seconds")[:limit]
    data = [
        {
            "id": s.id,
            "player_name": s.player_name,
            "seconds": s.seconds,
            "created_at": s.created_at.isoformat()
        }
        for s in qs
    ]
    return JsonResponse(data, safe=False)
