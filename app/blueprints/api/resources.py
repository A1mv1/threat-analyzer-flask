"""REST-API на Flask-RESTful."""
from __future__ import annotations

from flask import current_app, request
from flask_restful import Resource, reqparse
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from sqlalchemy import or_, func

from ...extensions import db
from ...models.measure import Measure
from ...models.tactic import Tactic
from ...models.threat import Threat
from ...models.user import User

TOKEN_TTL = 60 * 60 * 24


def _serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="api-token")


def _token_for(user: User) -> str:
    return _serializer().dumps({"uid": user.id, "role": user.role})


def _user_from_token(token: str) -> User | None:
    try:
        data = _serializer().loads(token, max_age=TOKEN_TTL)
    except (BadSignature, SignatureExpired):
        return None
    return db.session.get(User, data.get("uid"))


def _bearer_user() -> User | None:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    return _user_from_token(auth.removeprefix("Bearer ").strip())


def _build_threat_query():
    q = Threat.query
    search = (request.args.get("q") or "").strip()
    if search:
        like = f"%{search}%"
        q = q.filter(
            or_(
                Threat.name.ilike(like),
                Threat.description.ilike(like),
                Threat.fstec_id.ilike(like),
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


class ThreatListAPI(Resource):
    def get(self):
        page = request.args.get("page", 1, type=int)
        per_page = min(request.args.get("per_page", 50, type=int), 200)
        pagination = _build_threat_query().paginate(page=page, per_page=per_page, error_out=False)
        return {
            "items": [t.to_dict(with_relations=True) for t in pagination.items],
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
        }


class ThreatDetailAPI(Resource):
    def get(self, threat_id: int):
        threat = db.session.get(Threat, threat_id)
        if not threat:
            return {"error": "not found"}, 404
        data = threat.to_dict(with_relations=True)
        measure_ids = [m.strip() for m in (threat.measures_text or "").split(",") if m.strip()]
        if measure_ids and measure_ids != ["Б/Н"]:
            data["measures"] = [
                m.to_dict()
                for m in Measure.query.filter(Measure.identifier.in_(measure_ids)).all()
            ]
        else:
            data["measures"] = []
        return data


class MeasureListAPI(Resource):
    def get(self):
        return {"items": [m.to_dict() for m in Measure.query.order_by(Measure.identifier).all()]}


class TacticListAPI(Resource):
    def get(self):
        return {"items": [t.to_dict() for t in Tactic.query.order_by(Tactic.id).all()]}


class TacticDetailAPI(Resource):
    def get(self, tactic_id: int):
        tactic = db.session.get(Tactic, tactic_id)
        if not tactic:
            return {"error": "not found"}, 404
        return tactic.to_dict(with_threats=True)


class StatsAPI(Resource):
    def get(self):
        total = Threat.query.count()
        cia = {
            "confidentiality": Threat.query.filter_by(confidentiality=True).count(),
            "integrity": Threat.query.filter_by(integrity=True).count(),
            "availability": Threat.query.filter_by(availability=True).count(),
        }
        top_attackers = (
            db.session.query(Threat.attacker, func.count(Threat.id))
            .filter(Threat.attacker.isnot(None))
            .group_by(Threat.attacker)
            .order_by(func.count(Threat.id).desc())
            .limit(10)
            .all()
        )
        top_objects = (
            db.session.query(Threat.object_, func.count(Threat.id))
            .filter(Threat.object_.isnot(None))
            .group_by(Threat.object_)
            .order_by(func.count(Threat.id).desc())
            .limit(15)
            .all()
        )
        by_tactic = (
            db.session.query(Tactic.name, func.count(Threat.id))
            .join(Tactic.threats)
            .group_by(Tactic.id)
            .order_by(func.count(Threat.id).desc())
            .all()
        )
        return {
            "total_threats": total,
            "total_measures": Measure.query.count(),
            "total_tactics": Tactic.query.count(),
            "cia": cia,
            "top_attackers": [{"name": n, "count": c} for n, c in top_attackers],
            "top_objects": [{"name": n, "count": c} for n, c in top_objects],
            "by_tactic": [{"name": n, "count": c} for n, c in by_tactic],
        }


_token_parser = reqparse.RequestParser()
_token_parser.add_argument("email", required=True, location=["json", "form"])
_token_parser.add_argument("password", required=True, location=["json", "form"])


class AuthTokenAPI(Resource):
    def post(self):
        args = _token_parser.parse_args()
        email = (args["email"] or "").lower().strip()
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(args["password"]):
            return {"error": "invalid credentials"}, 401
        return {"token": _token_for(user), "user": user.to_dict()}


class MeAPI(Resource):
    def get(self):
        user = _bearer_user()
        if not user:
            return {"error": "unauthorized"}, 401
        return user.to_dict()
