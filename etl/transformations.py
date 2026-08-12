import re
from decimal import Decimal, InvalidOperation

import pandas as pd
from unidecode import unidecode

REQUIRED = {"codigo_infobras", "nombre", "entidad", "estado", "departamento", "ultima_actualizacion", "fuente"}


def normalize_column(value):
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", unidecode(str(value)).lower())).strip("_")


def clean_text(value):
    if pd.isna(value): return None
    cleaned = " ".join(str(value).strip().split())
    return cleaned or None


def clean_number(value):
    if pd.isna(value) or value == "": return None
    try:
        text = re.sub(r"[^0-9,.-]", "", str(value)).replace(",", "")
        return Decimal(text)
    except (InvalidOperation, ValueError): return None


def transform(df):
    df = df.copy(); df.columns = [normalize_column(x) for x in df.columns]
    missing = REQUIRED - set(df.columns)
    if missing: raise ValueError(f"Faltan columnas requeridas: {', '.join(sorted(missing))}")
    selected = ["codigo_infobras","cui","nombre","entidad","contratista","estado","departamento","provincia","distrito","direccion","presupuesto_inicial","presupuesto_actualizado","avance_programado","avance_ejecutado","dias_retraso","causa_registrada","acciones_pendientes","comentarios","ultima_actualizacion","latitud","longitud","coordenadas_simuladas","fuente","datos_simulados"]
    for col in selected:
        if col not in df: df[col] = None
    text_cols = [x for x in selected if x not in {"presupuesto_inicial","presupuesto_actualizado","avance_programado","avance_ejecutado","dias_retraso","latitud","longitud","ultima_actualizacion","coordenadas_simuladas","datos_simulados"}]
    for col in text_cols: df[col] = df[col].map(clean_text)
    for col in ["presupuesto_inicial","presupuesto_actualizado","avance_programado","avance_ejecutado","dias_retraso","latitud","longitud"]: df[col] = df[col].map(clean_number)
    df["ultima_actualizacion"] = pd.to_datetime(df["ultima_actualizacion"], errors="coerce").dt.date
    df = df.dropna(subset=list(REQUIRED)).copy()
    df = df.sort_values("ultima_actualizacion").drop_duplicates("codigo_infobras", keep="last")
    df["coordenadas_simuladas"] = df["coordenadas_simuladas"].fillna(False).astype(bool); df["datos_simulados"] = df["datos_simulados"].fillna(False).astype(bool)
    return df[selected]
