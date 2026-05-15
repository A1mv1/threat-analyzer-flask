"""Мера защиты (по Приказу ФСТЭК №17 и пр.)."""
from __future__ import annotations

from ..extensions import db


class Measure(db.Model):
    __tablename__ = "measures"

    id = db.Column(db.Integer, primary_key=True)
    identifier = db.Column(db.String(50), nullable=False, index=True)
    name = db.Column(db.String(500), nullable=False)
    normative_doc = db.Column(db.String(255), nullable=True)

    __table_args__ = (
        db.UniqueConstraint("identifier", "normative_doc", name="uq_measure_ident_doc"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "identifier": self.identifier,
            "name": self.name,
            "normative_doc": self.normative_doc,
        }

    def __repr__(self) -> str:
        return f"<Measure {self.identifier} {self.name[:30]}...>"
