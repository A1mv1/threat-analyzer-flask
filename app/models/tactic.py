"""Тактика MITRE ATT&CK (этап жизненного цикла атаки)."""
from __future__ import annotations

from ..extensions import db


class Tactic(db.Model):
    __tablename__ = "tactics"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)

    def to_dict(self, with_threats: bool = False) -> dict:
        threats_q = self.threats
        try:
            count = threats_q.count()
        except AttributeError:
            count = len(threats_q)
        data = {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "threats_count": count,
        }
        if with_threats:
            data["threats"] = [
                {"id": t.id, "name": t.name, "fstec_id": t.fstec_id} for t in threats_q
            ]
        return data

    def __repr__(self) -> str:
        return f"<Tactic {self.name}>"
