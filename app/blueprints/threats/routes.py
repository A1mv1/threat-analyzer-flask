"""Каталог угроз: список с фильтрами/пагинацией, детальная карточка, экспорт."""
from __future__ import annotations

from flask import Response, abort, render_template, request
from sqlalchemy import or_

from ...extensions import db
from ...models.measure import Measure
from ...models.tactic import Tactic
from ...models.threat import Threat
from ...services.exporter import threats_to_csv, threats_to_json
from . import bp

PER_PAGE = 20


def _build_query():
    q = Threat.query

    search = (request.args.get("q") or "").strip()
    if search:
        like = f"%{search}%"
        q = q.filter(
            or_(
                Threat.name.ilike(like),
                Threat.description.ilike(like),
                Threat.fstec_id.ilike(like),
                Threat.object_.ilike(like),
                Threat.attacker.ilike(like),
            )
        )

    if request.args.get("confidentiality") == "1":
        q = q.filter(Threat.confidentiality.is_(True))
    if request.args.get("integrity") == "1":
        q = q.filter(Threat.integrity.is_(True))
    if request.args.get("availability") == "1":
        q = q.filter(Threat.availability.is_(True))

    tactic_id = request.args.get("tactic", type=int)
    if tactic_id:
        q = q.filter(Threat.tactics.any(Tactic.id == tactic_id))

    attacker = request.args.get("attacker")
    if attacker:
        q = q.filter(Threat.attacker == attacker)

    obj = request.args.get("object")
    if obj:
        q = q.filter(Threat.object_ == obj)

    return q.order_by(Threat.id.asc())


@bp.route("/")
def index():
    page = request.args.get("page", 1, type=int)
    query = _build_query()
    pagination = query.paginate(page=page, per_page=PER_PAGE, error_out=False)

    tactics = Tactic.query.order_by(Tactic.name).all()
    attackers = [
        a[0] for a in db.session.query(Threat.attacker).distinct().order_by(Threat.attacker).all()
        if a[0]
    ]
    objects = [
        o[0] for o in db.session.query(Threat.object_).distinct().order_by(Threat.object_).all()
        if o[0]
    ]

    return render_template(
        "threats/index.html",
        pagination=pagination,
        threats=pagination.items,
        tactics=tactics,
        attackers=attackers,
        objects=objects,
        total=pagination.total,
    )


@bp.route("/<int:threat_id>")
def detail(threat_id: int):
    threat = db.session.get(Threat, threat_id)
    if not threat:
        abort(404)

    measure_ids = [m.strip() for m in (threat.measures_text or "").split(",") if m.strip()]
    related_measures = []
    if measure_ids and measure_ids != ["Б/Н"]:
        related_measures = Measure.query.filter(Measure.identifier.in_(measure_ids)).all()

    return render_template(
        "threats/detail.html", threat=threat, related_measures=related_measures
    )


@bp.route("/export.csv")
def export_csv():
    threats = _build_query().all()
    return Response(
        threats_to_csv(threats),
        mimetype="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="threats.csv"',
        },
    )


@bp.route("/export.json")
def export_json():
    threats = _build_query().all()
    return Response(
        threats_to_json(threats),
        mimetype="application/json; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="threats.json"',
        },
    )
