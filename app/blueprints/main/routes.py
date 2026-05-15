"""Главная страница со статистикой."""
from flask import render_template
from sqlalchemy import func

from ...extensions import db
from ...models.measure import Measure
from ...models.tactic import Tactic
from ...models.threat import Threat
from . import bp


@bp.route("/")
def index():
    stats = {
        "threats": Threat.query.count(),
        "measures": Measure.query.count(),
        "tactics": Tactic.query.count(),
        "cia_all": Threat.query.filter_by(
            confidentiality=True, integrity=True, availability=True
        ).count(),
    }

    top_objects = (
        db.session.query(Threat.object_, func.count(Threat.id).label("cnt"))
        .filter(Threat.object_.isnot(None))
        .group_by(Threat.object_)
        .order_by(func.count(Threat.id).desc())
        .limit(5)
        .all()
    )
    top_attackers = (
        db.session.query(Threat.attacker, func.count(Threat.id).label("cnt"))
        .filter(Threat.attacker.isnot(None))
        .group_by(Threat.attacker)
        .order_by(func.count(Threat.id).desc())
        .limit(5)
        .all()
    )

    return render_template(
        "main/index.html",
        stats=stats,
        top_objects=top_objects,
        top_attackers=top_attackers,
    )


@bp.route("/about")
def about():
    return render_template("main/about.html")
