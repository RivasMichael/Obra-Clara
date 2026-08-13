import re
from math import asin, cos, radians, sin, sqrt

import requests
from unidecode import unidecode

from app.models import Obra

DEPARTAMENTOS = {
    "AMAZONAS", "ANCASH", "APURIMAC", "AREQUIPA", "AYACUCHO", "CAJAMARCA",
    "CALLAO", "CUSCO", "HUANCAVELICA", "HUANUCO", "ICA", "JUNIN", "LA LIBERTAD",
    "LAMBAYEQUE", "LIMA", "LORETO", "MADRE DE DIOS", "MOQUEGUA", "PASCO",
    "PIURA", "PUNO", "SAN MARTIN", "TACNA", "TUMBES", "UCAYALI",
}
ALIASES = {
    "LIMA PROVINCE": "LIMA",
    "PROVINCIA DE LIMA": "LIMA",
    "LIMA METROPOLITANA": "LIMA",
    "REGION DE LIMA": "LIMA",
    "CALLAO REGION": "CALLAO",
    "PROVINCIA CONSTITUCIONAL DEL CALLAO": "CALLAO",
    "CUZCO": "CUSCO",
}


def normalizar_departamento(value):
    normalized = re.sub(r"\s+", " ", unidecode(str(value or "")).upper()).strip()
    normalized = ALIASES.get(normalized, normalized)
    for departamento in DEPARTAMENTOS:
        if departamento == normalized or departamento in normalized:
            return departamento
    return None


def departamento_desde_ubicacion(latitud, longitud):
    response = requests.get(
        "https://nominatim.openstreetmap.org/reverse",
        params={"lat": latitud, "lon": longitud, "format": "jsonv2", "zoom": 5,
                "addressdetails": 1, "accept-language": "es"},
        headers={"User-Agent": "ObraClara/1.0 contacto-academico"},
        timeout=12,
    )
    response.raise_for_status()
    address = response.json().get("address", {})
    for key in ("state", "region", "city", "county"):
        departamento = normalizar_departamento(address.get(key))
        if departamento:
            return departamento
    return None


def obras_por_departamento(departamento, limite=3):
    departamento = normalizar_departamento(departamento)
    if not departamento:
        return []
    return (Obra.query.filter(Obra.departamento == departamento)
            .order_by(Obra.avance_ejecutado.desc().nullslast(),
                      Obra.presupuesto_actualizado.desc().nullslast(), Obra.id)
            .limit(min(max(limite, 1), 5)).all())

def distancia_km(lat1, lon1, lat2, lon2):
    radio = 6371.0
    dlat, dlon = radians(float(lat2) - lat1), radians(float(lon2) - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(float(lat2))) * sin(dlon / 2) ** 2
    return 2 * radio * asin(sqrt(a))


def obras_cercanas(latitud, longitud, limite=3):
    """Compatibilidad para registros que sí cuentan con coordenadas."""
    obras = Obra.query.filter(Obra.latitud.isnot(None), Obra.longitud.isnot(None)).all()
    resultados = [(obra, distancia_km(latitud, longitud, obra.latitud, obra.longitud)) for obra in obras]
    return sorted(resultados, key=lambda item: item[1])[:min(limite, 3)]


def responder_con_datos(obra, pregunta):
    """Respuesta local compatible cuando no se usa Gemma."""
    if len(pregunta.strip()) > 500:
        raise ValueError("La pregunta no puede superar 500 caracteres.")
    texto = pregunta.lower()
    if "presupuesto" in texto:
        return (f"El presupuesto actualizado registrado es S/ {obra.presupuesto_actualizado:,.2f}."
                if obra.presupuesto_actualizado else "El presupuesto no está registrado.")
    if "avance" in texto:
        return f"El avance ejecutado registrado es {obra.avance_ejecutado}% y el programado {obra.avance_programado}%."
    if "retras" in texto or "parali" in texto:
        return f"Se registran {obra.dias_retraso or 0} días. Causa: {obra.causa_registrada or 'No registrada'}."
    return f"Estado: {obra.estado}; entidad: {obra.entidad}."
