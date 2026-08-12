import argparse
import logging
import os
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import pandas as pd
import requests
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

from etl.transformations import transform

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
LOG = logging.getLogger("obraclara.etl")


def source_path(value):
    if value.startswith(("https://", "http://")):
        response = requests.get(value, timeout=60); response.raise_for_status()
        tmp = NamedTemporaryFile(suffix=".xlsx", delete=False); tmp.write(response.content); tmp.close()
        return Path(tmp.name), True
    return Path(value), False


def publish(df, database_url):
    engine = create_engine(database_url, pool_pre_ping=True)
    with engine.begin() as connection:
        df.to_sql("obras_staging", connection, if_exists="replace", index=False)
        if connection.dialect.name == "postgresql":
            connection.execute(text("LOCK TABLE obras IN EXCLUSIVE MODE"))
        connection.execute(text("DELETE FROM obras"))
        columns = ",".join(df.columns); connection.execute(text(f"INSERT INTO obras ({columns}) SELECT {columns} FROM obras_staging"))
        connection.execute(text("DROP TABLE obras_staging"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_obras_estado_departamento ON obras (estado, departamento)"))
    LOG.info("Publicación transaccional completada: %d registros", len(df))


def run(source, database_url):
    path, temporary = source_path(source)
    try:
        if not path.is_file(): raise FileNotFoundError(f"No existe el archivo de entrada: {path.name}")
        df = transform(pd.read_excel(path, engine="openpyxl"))
        if df.empty: raise ValueError("La transformación no produjo registros válidos; se conserva la tabla principal.")
        publish(df, database_url)
    finally:
        if temporary: path.unlink(missing_ok=True)


def main():
    load_dotenv(); parser=argparse.ArgumentParser(description="ETL transaccional de ObraClara"); parser.add_argument("--source", default=os.getenv("ETL_SOURCE")); args=parser.parse_args()
    database_url=os.getenv("DATABASE_URL")
    if not args.source or not database_url: LOG.error("Configura ETL_SOURCE/--source y DATABASE_URL."); return 2
    try: run(args.source, database_url); return 0
    except Exception as exc: LOG.error("ETL cancelado sin publicar: %s", exc); return 1


if __name__ == "__main__": sys.exit(main())
