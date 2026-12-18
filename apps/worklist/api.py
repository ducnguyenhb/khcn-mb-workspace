"""REST API công việc (/api/tasks) và ghi chú (/api/notes)."""
from apps.core.utils import api_view, body, ok

from . import services


@api_view(["GET", "POST"])
def tasks(request):
    if request.method == "POST":
        return ok(services.save_task(request.user, body(request)), status=201)
    return ok(services.list_tasks(request.user))


@api_view(["PUT", "DELETE"])
def task_detail(request, ma):
    if request.method == "DELETE":
        services.delete_task(request.user, ma)
        return ok(True)
    return ok(services.save_task(request.user, body(request), ma))


@api_view(["PUT"])
def task_status(request, ma):
    return ok(services.set_task_status(request.user, ma, body(request).get("trangThai", "")))


@api_view(["GET", "POST"])
def notes(request):
    if request.method == "POST":
        d = body(request)
        return ok(services.add_note(request.user, d.get("noiDung", ""), d.get("maKH")), status=201)
    return ok(services.list_notes(request.user))


@api_view(["DELETE"])
def note_detail(request, ma):
    services.delete_note(request.user, ma)
    return ok(True)


@api_view(["PUT"])
def note_pin(request, ma):
    return ok(services.toggle_pin(request.user, ma))
