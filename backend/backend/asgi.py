from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application
from django.urls import path
from gameapi.consumers import LiveMetricsConsumer

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": URLRouter([ path("ws/live/", LiveMetricsConsumer.as_asgi()) ])
})