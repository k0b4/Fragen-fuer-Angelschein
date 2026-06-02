from collections.abc import Mapping
from io import BytesIO

from openpyxl import load_workbook
from sqlalchemy.orm import Session

from ..models import Question

REQUIRED_LOGICAL_COLUMNS = {"fachgebiet", "frage", "option_a", "option_b", "option_c", "solution"}

COLUMN_ALIASES = {
    "fachgebiet": ["fachgebiet"],
    "frage": ["frage"],
    "option_a": ["option_a", "optiona"],
    "option_b": ["option_b", "optionb"],
    "option_c": ["option_c", "optionc"],
    "option_d": ["option_d", "optiond"],
    "solution": ["richtige_option", "loesung", "lösung", "solution"],
    "erklaerung": ["erklaerung", "erklärung"],
}


def _normalize_header(value: str) -> str:
    return value.strip().lower().replace(" ", "_")


def _resolve_column(header_map: Mapping[str, int], logical_name: str) -> str | None:
    aliases = COLUMN_ALIASES.get(logical_name, [logical_name])
    for alias in aliases:
        if alias in header_map:
            return alias
    return None


def _normalize_solution(solution_raw: str, option_a: str, option_b: str, option_c: str, option_d: str) -> str | None:
    value = solution_raw.strip()
    if not value:
        return None

    upper_value = value.upper()
    if upper_value in {"A", "B", "C", "D"}:
        return upper_value

    if upper_value in {"1", "2", "3", "4"}:
        return {"1": "A", "2": "B", "3": "C", "4": "D"}[upper_value]

    option_token_map = {
        "OPTION_A": "A",
        "OPTION_B": "B",
        "OPTION_C": "C",
        "OPTION_D": "D",
        "A)": "A",
        "B)": "B",
        "C)": "C",
        "D)": "D",
    }
    if upper_value in option_token_map:
        return option_token_map[upper_value]

    normalized_options = {
        option_a.strip().casefold(): "A",
        option_b.strip().casefold(): "B",
        option_c.strip().casefold(): "C",
    }
    if option_d.strip():
        normalized_options[option_d.strip().casefold()] = "D"

    return normalized_options.get(value.casefold())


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

    resolved_columns: dict[str, str | None] = {
        logical_name: _resolve_column(header_map, logical_name)
        for logical_name in COLUMN_ALIASES.keys()
    }

    missing_logical = sorted(
        logical_name for logical_name in REQUIRED_LOGICAL_COLUMNS if resolved_columns.get(logical_name) is None
    )
    if missing_logical:
        raise ValueError(
            "Fehlende Pflichtspalten. Erwartet sind mindestens: "
            "Fachgebiet, Frage, Option_A, Option_B, Option_C und Loesung (bzw. richtige_option)."
        )

    if replace_existing:
        db.query(Question).delete()
        db.commit()

    imported = 0
    skipped = 0

    for row in rows[1:]:
        if row is None:
            skipped += 1
            continue

        def value(logical_name: str) -> str:
            column_name = resolved_columns.get(logical_name)
            if column_name is None:
                return ""
            cell_value = row[header_map[column_name]] if header_map[column_name] < len(row) else None
            return "" if cell_value is None else str(cell_value).strip()

        fachgebiet_text = value("fachgebiet")
        frage = value("frage")
        option_a = value("option_a")
        option_b = value("option_b")
        option_c = value("option_c")
        option_d = value("option_d")
        if not option_d:
            option_d = ""
        loesung_raw = value("solution")
        richtige_option = _normalize_solution(loesung_raw, option_a, option_b, option_c, option_d)
        erklaerung = value("erklaerung") if resolved_columns.get("erklaerung") is not None else None

        if not all([fachgebiet_text, frage, option_a, option_b, option_c]) or richtige_option is None:
            skipped += 1
            continue

        try:
            fachgebiet = int(float(fachgebiet_text))
        except ValueError:
            skipped += 1
            continue

        valid_options = {"A", "B", "C", "D"} if option_d else {"A", "B", "C"}
        if fachgebiet < 1 or fachgebiet > 6 or richtige_option not in valid_options:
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
