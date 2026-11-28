from flask import Blueprint, g, jsonify, request

from api.auth.guards import auth_required, monitor_required
from api.common import check_rate_limit, get_json_body, parse_pagination

from .services import SlotService

bp = Blueprint("slots", __name__, url_prefix="/slots")


@bp.get("")
@auth_required
def list_slots():
    """Horários futuros. Filtros opcionais: ?offering_id=off-ihc&limit=200&offset=0"""
    limit, offset = parse_pagination(default_limit=200, max_limit=200)
    slots = SlotService.list_slots(request.args.get("offering_id"), limit=limit, offset=offset)
    return jsonify({"slots": slots})


@bp.post("")
@monitor_required
def publish_slot():
    check_rate_limit("slots_publish", max_requests=30, window_seconds=60, key_suffix=str(g.current_user["id"]))
    slot = SlotService.publish(g.current_user, get_json_body())
    return jsonify({"slot": slot}), 201


@bp.delete("/<int:slot_id>")
@monitor_required
def delete_slot(slot_id: int):
    SlotService.delete(g.current_user, slot_id)
    return "", 204
