"""Модель угрозы и ассоциативная таблица угроза-тактика."""
from __future__ import annotations

from ..extensions import db

threat_tactic = db.Table(
    "threat_tactic",
    db.Column("threat_id", db.Integer, db.ForeignKey("threats.id", ondelete="CASCADE"), primary_key=True),
    db.Column("tactic_id", db.Integer, db.ForeignKey("tactics.id", ondelete="CASCADE"), primary_key=True),
)


class Threat(db.Model):
    __tablename__ = "threats"

    id = db.Column(db.Integer, primary_key=True)
    fstec_id = db.Column(db.String(50), unique=True, nullable=False, index=True)
    name = db.Column(db.String(500), nullable=False)
    description = db.Column(db.Text, nullable=True)
    attacker = db.Column(db.String(500), nullable=True, index=True)
    object_ = db.Column("object", db.String(500), nullable=True, index=True)
    confidentiality = db.Column(db.Boolean, default=False, nullable=False)
    integrity = db.Column(db.Boolean, default=False, nullable=False)
    availability = db.Column(db.Boolean, default=False, nullable=False)
    measures_text = db.Column(db.Text, nullable=True)

    tactics = db.relationship(
        "Tactic",
        secondary=threat_tactic,
        backref=db.backref("threats", lazy="dynamic"),
        lazy="joined",
    )

    def to_dict(self, with_relations: bool = False) -> dict:
        data = {
            "id": self.id,
            "fstec_id": self.fstec_id,
            "name": self.name,
            "description": self.description,
            "attacker": self.attacker,
            "object": self.object_,
            "cia": {
                "confidentiality": self.confidentiality,
                "integrity": self.integrity,
                "availability": self.availability,
            },
            "measures_text": self.measures_text,
        }
        if with_relations:
            data["tactics"] = [{"id": t.id, "name": t.name} for t in self.tactics]
        return data

    def __repr__(self) -> str:
        return f"<Threat {self.fstec_id} {self.name[:40]}...>"
