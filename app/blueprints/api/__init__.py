from flask import Blueprint
from flask_restful import Api

bp = Blueprint("api", __name__)
api = Api(bp)

from . import resources  # noqa: E402,F401

api.add_resource(resources.ThreatListAPI, "/threats")
api.add_resource(resources.ThreatDetailAPI, "/threats/<int:threat_id>")
api.add_resource(resources.MeasureListAPI, "/measures")
api.add_resource(resources.TacticListAPI, "/tactics")
api.add_resource(resources.TacticDetailAPI, "/tactics/<int:tactic_id>")
api.add_resource(resources.StatsAPI, "/stats")
api.add_resource(resources.AuthTokenAPI, "/auth/token")
api.add_resource(resources.MeAPI, "/me")
