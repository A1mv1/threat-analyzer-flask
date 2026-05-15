"""Каталог мер защиты."""
from flask import render_template, request

from ...models.measure import Measure
from . import bp


@bp.route("/")
def index():
    search = (request.args.get("q") or "").strip()
    doc = (request.args.get("doc") or "").strip()

    query = Measure.query
    if search:
        like = f"%{search}%"
        query = query.filter(
            (Measure.name.ilike(like)) | (Measure.identifier.ilike(like))
        )
    if doc:
        query = query.filter(Measure.normative_doc == doc)

    measures = query.order_by(Measure.identifier).all()
    docs = [d[0] for d in Measure.query.with_entities(Measure.normative_doc).distinct().all() if d[0]]

    return render_template("measures/index.html", measures=measures, docs=docs)
