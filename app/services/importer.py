from collections.abc import Mapping
from io import BytesIO

from openpyxl import load_workbook
from sqlalchemy.orm import Session

from ..models import Question

REQUIRED_COLUMNS = {
    "fachgebiet",
    "frage",
    "option_a",
    "option_b",
    "option_c",
    "option_d",
    "richtige_option",
}


def _normalize_header(value: str) -> str:
    return value.strip().lower().replace(" ", "_")


def import_questions_from_xlsx(db: Session, content: bytes, replace_existing: bool = False) -> tuple[int, int]:
    workbook = load_workbook(filename=BytesIO(content), read_only=True, data_only=True)
    sheet = workbook.active

    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        raise ValueError("Die XLSX-Datei enthält keine Daten.")

    headers = rows[0]
    if headers is None:
        raise ValueError("Header-Zeile fehlt.")

    header_map: Mapping[str, int] = {
        _normalize_header(str(name)): index for index, name in enumerate(headers) if name is not None
    }

    missing = REQUIRED_COLUMNS - set(header_map.keys())
    if missing:
        raise ValueError(f"Fehlende Pflichtspalten: {', '.join(sorted(missing))}")

    if replace_existing:
        db.query(Question).delete()
        db.commit()

    imported = 0
    skipped = 0

    for row in rows[1:]:
        if row is None:
            skipped += 1
            continue

        def value(name: str) -> str:
            cell_value = row[header_map[name]] if header_map[name] < len(row) else None
            return "" if cell_value is None else str(cell_value).strip()

        fachgebiet_text = value("fachgebiet")
        frage = value("frage")
        option_a = value("option_a")
        option_b = value("option_b")
        option_c = value("option_c")
        option_d = value("option_d")
        richtige_option = value("richtige_option").upper()
        erklaerung = value("erklaerung") if "erklaerung" in header_map else None

        if not all([fachgebiet_text, frage, option_a, option_b, option_c, option_d, richtige_option]):
            skipped += 1
            continue

        try:
            fachgebiet = int(float(fachgebiet_text))
        except ValueError:
            skipped += 1
            continue

        if fachgebiet < 1 or fachgebiet > 6 or richtige_option not in {"A", "B", "C", "D"}:
            skipped += 1
            continue

        question = Question(
            fachgebiet=fachgebiet,
            frage=frage,
            option_a=option_a,
            option_b=option_b,
            option_c=option_c,
            option_d=option_d,
            richtige_option=richtige_option,
            erklaerung=erklaerung,
        )
        db.add(question)
        imported += 1

    db.commit()
    workbook.close()
    return imported, skipped
