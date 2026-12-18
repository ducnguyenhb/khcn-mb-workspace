from apps.core.utils import api_view, body, ok

from . import services


@api_view(["GET"])
def alerts(request):                                 # GET /api/alerts
    return ok(services.compute_alerts(request.user))


@api_view(["PUT"])
def resolve(request, ma):                            # PUT /api/alerts/{id}/resolve  {undo}
    services.resolve_alert(request.user, ma, bool(body(request).get("undo")))
    return ok(True)
