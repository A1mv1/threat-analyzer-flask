"""Тактики MITRE ATT&CK."""
from flask import abort, render_template

from ...extensions import db
from ...models.tactic import Tactic
from . import bp


@bp.route("/")
def index():
    tactics = Tactic.query.order_by(Tactic.id).all()
    return render_template("tactics/index.html", tactics=tactics)


@bp.route("/<int:tactic_id>")
def detail(tactic_id: int):
    tactic = db.session.get(Tactic, tactic_id)
    if not tactic:
        abort(404)
    threats = tactic.threats.order_by("id").all()
    return render_template("tactics/detail.html", tactic=tactic, threats=threats)
