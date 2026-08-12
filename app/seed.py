import json
from datetime import date
from pathlib import Path

from app.extensions import db
from app.models import Obra


def load_demo_data():
    path = Path(__file__).parent / "data" / "obras_demo.json"
    items = json.loads(path.read_text(encoding="utf-8"))
    count = 0
    for item in items:
        if Obra.query.filter_by(codigo_infobras=item["codigo_infobras"]).first():
            continue
        item["ultima_actualizacion"] = date.fromisoformat(item["ultima_actualizacion"])
        db.session.add(Obra(**item))
        count += 1
    db.session.commit()
    return count
