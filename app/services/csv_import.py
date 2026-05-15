"""Импорт CSV-данных в БД.

Поддерживает три типа файлов:
- threats:  колонки ID, Наименование, Тактическая_задача, Описание, Ид_ФСТЭК,
            Нарушитель, Объект, Конфиденциальность, Целостность, Доступность,
            Меры_защиты_текст
- measures: колонки ID, Название, Идентификатор, Нормативный документ
- tactics:  колонки ID, Название, Описание, Связанные угрозы, Количество угроз
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from ..extensions import db
from ..models.measure import Measure
from ..models.tactic import Tactic
from ..models.threat import Threat

_YES_VALUES = {"да", "yes", "1", "true", "истина"}


def _yes(value: str | None) -> bool:
    return (value or "").strip().lower() in _YES_VALUES


def _open_csv(path: Path):
    return open(path, "r", encoding="utf-8-sig", newline="")


def _iter_rows(path: Path) -> Iterable[dict]:
    with _open_csv(path) as fp:
        reader = csv.DictReader(fp)
        for row in reader:
            yield {(k or "").strip(): (v or "").strip() for k, v in row.items()}


def import_tactics(path: Path) -> tuple[int, int]:
    """Импорт тактик. Возвращает (создано, обновлено)."""
    created = updated = 0
    for row in _iter_rows(path):
        name = row.get("Название") or row.get("name")
        if not name:
            continue
        description = row.get("Описание") or row.get("description")
        tactic = Tactic.query.filter_by(name=name).first()
        if tactic:
            tactic.description = description or tactic.description
            updated += 1
        else:
            db.session.add(Tactic(name=name, description=description))
            created += 1
    db.session.commit()
    return created, updated


def import_measures(path: Path) -> tuple[int, int]:
    """Импорт мер защиты."""
    created = updated = 0
    for row in _iter_rows(path):
        identifier = row.get("Идентификатор") or row.get("identifier")
        name = row.get("Название") or row.get("name")
        doc = row.get("Нормативный документ") or row.get("normative_doc")
        if not identifier or not name:
            continue
        measure = Measure.query.filter_by(identifier=identifier, normative_doc=doc).first()
        if measure:
            measure.name = name
            updated += 1
        else:
            db.session.add(Measure(identifier=identifier, name=name, normative_doc=doc))
            created += 1
    db.session.commit()
    return created, updated


def import_threats(path: Path) -> tuple[int, int]:
    """Импорт угроз + связи с тактиками."""
    created = updated = 0
    tactic_cache: dict[str, Tactic] = {t.name: t for t in Tactic.query.all()}

    for row in _iter_rows(path):
        fstec_id = row.get("Ид_ФСТЭК") or row.get("fstec_id") or row.get("ID")
        name = row.get("Наименование") or row.get("name")
        if not fstec_id or not name:
            continue

        description = row.get("Описание")
        attacker = row.get("Нарушитель")
        obj = row.get("Объект")
        conf = _yes(row.get("Конфиденциальность"))
        integ = _yes(row.get("Целостность"))
        avail = _yes(row.get("Доступность"))
        measures_text = row.get("Меры_защиты_текст")

        threat = Threat.query.filter_by(fstec_id=str(fstec_id)).first()
        if threat:
            threat.name = name
            threat.description = description
            threat.attacker = attacker
            threat.object_ = obj
            threat.confidentiality = conf
            threat.integrity = integ
            threat.availability = avail
            threat.measures_text = measures_text
            updated += 1
        else:
            threat = Threat(
                fstec_id=str(fstec_id),
                name=name,
                description=description,
                attacker=attacker,
                object_=obj,
                confidentiality=conf,
                integrity=integ,
                availability=avail,
                measures_text=measures_text,
            )
            db.session.add(threat)
            created += 1

        tactic_names_raw = row.get("Тактическая_задача") or row.get("tactics") or ""
        tactic_names = [n.strip() for n in tactic_names_raw.split(",") if n.strip()]
        threat.tactics = []
        for tname in tactic_names:
            tactic = tactic_cache.get(tname)
            if tactic is None:
                tactic = Tactic(name=tname)
                db.session.add(tactic)
                db.session.flush()
                tactic_cache[tname] = tactic
            threat.tactics.append(tactic)

    db.session.commit()
    return created, updated


def import_by_kind(kind: str, path: Path) -> tuple[int, int]:
    if kind == "threats":
        return import_threats(path)
    if kind == "measures":
        return import_measures(path)
    if kind == "tactics":
        return import_tactics(path)
    raise ValueError(f"Неизвестный тип импорта: {kind}")
