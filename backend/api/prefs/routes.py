from flask import Blueprint, g, jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request

from api.auth.guards import _parse_jwt_user_id, auth_required
from api.common import get_json_body

from .services import PrefsService

bp = Blueprint("prefs", __name__, url_prefix="/prefs")


@bp.get("")
def get_prefs():
    verify_jwt_in_request()
    user_id = _parse_jwt_user_id()
    token_tv = get_jwt().get("tv", 0)
    response = jsonify(PrefsService.get_prefs_authenticated(user_id, token_tv))
    response.headers["Cache-Control"] = "no-store"
    return response


@bp.put("")
@auth_required
def put_prefs():
    response = jsonify(PrefsService.save_prefs(g.current_user["id"], get_json_body()))
    response.headers["Cache-Control"] = "no-store"
    return response


@bp.delete("")
@auth_required
def delete_prefs():
    response = jsonify(PrefsService.reset_prefs(g.current_user["id"]))
    response.headers["Cache-Control"] = "no-store"
    return response
