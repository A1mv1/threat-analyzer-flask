"""Экспорт угроз в CSV / JSON."""
from __future__ import annotations

import csv
import io
import json
from typing import Iterable

from ..models.threat import Threat

HEADERS = [
    "ID",
    "Ид_ФСТЭК",
    "Наименование",
    "Описание",
    "Тактическая_задача",
    "Нарушитель",
    "Объект",
    "Конфиденциальность",
    "Целостность",
    "Доступность",
    "Меры_защиты_текст",
]


def _bool_ru(v: bool) -> str:
    return "Да" if v else "Нет"


def threats_to_csv(threats: Iterable[Threat]) -> str:
    buf = io.StringIO()
    buf.write("\ufeff")
    writer = csv.writer(buf, quoting=csv.QUOTE_ALL)
    writer.writerow(HEADERS)
    for t in threats:
        writer.writerow(
            [
                t.id,
                t.fstec_id,
                t.name,
                t.description or "",
                ",".join(tac.name for tac in t.tactics),
                t.attacker or "",
                t.object_ or "",
                _bool_ru(t.confidentiality),
                _bool_ru(t.integrity),
                _bool_ru(t.availability),
                t.measures_text or "",
            ]
        )
    return buf.getvalue()


def threats_to_json(threats: Iterable[Threat]) -> str:
    return json.dumps(
        [t.to_dict(with_relations=True) for t in threats],
        ensure_ascii=False,
        indent=2,
    )
