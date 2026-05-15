"""Фикстуры pytest."""
import pytest

from app import create_app
from app.extensions import db
from app.models.measure import Measure
from app.models.tactic import Tactic
from app.models.threat import Threat
from app.models.user import User


@pytest.fixture
def app():
    application = create_app("testing")
    with application.app_context():
        db.create_all()
        _seed_min(db)
        yield application
        db.session.remove()
        db.drop_all()


def _seed_min(db_):
    tac = Tactic(name="Тестовая тактика", description="desc")
    db_.session.add(tac)

    m = Measure(identifier="ИАФ.1", name="Идентификация и аутентификация", normative_doc="Приказ ФСТЭК №17")
    db_.session.add(m)

    t = Threat(
        fstec_id="999",
        name="Тестовая угроза",
        description="описание",
        attacker="Внешний нарушитель",
        object_="Тестовый объект",
        confidentiality=True,
        integrity=False,
        availability=True,
        measures_text="ИАФ.1",
    )
    t.tactics.append(tac)
    db_.session.add(t)
    db_.session.commit()


@pytest.fixture
def client(app):
    return app.test_client()
