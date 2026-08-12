import json
import re

import requests
from flask import current_app

from app.analysis.validators import validar_respuesta


class AnalysisError(Exception):
    pass

def _texto_final(response_data):
    parts = response_data["candidates"][0]["content"]["parts"]
    textos = [part.get("text", "").strip() for part in parts if not part.get("thought") and part.get("text")]
    if not textos:
        raise ValueError("El proveedor no devolvió una respuesta final.")
    return textos[-1]


def _demo_analysis(texto):
    frases = [x.strip() for x in re.split(r"(?<=[.!?])\s+", texto.strip()) if x.strip()]
    evidencia = frases[0][:500]
    lower = texto.lower()
    estado = next((x for x in ["paralizada", "en ejecución", "culminada", "retrasada"] if x in lower), "No identificado")
    return {
        "estado_identificado": estado.capitalize(),
        "causa_registrada": evidencia if any(x in lower for x in ["debido", "causa", "por falta"]) else "No identificada en el fragmento",
        "accion_pendiente": "Revisar el fragmento y contrastar con la fuente oficial",
        "evidencia_textual": evidencia,
        "resumen_ciudadano": f"El texto indica un estado: {estado}. La información requiere verificación oficial.",
        "modo": "demostrativo",
    }


def analizar_texto(texto):
    api_key = current_app.config.get("GEMMA_API_KEY")
    if not api_key:
        return _demo_analysis(texto)
    prompt = (
        "Analiza solo el texto entregado. No atribuyas culpables, no menciones corrupción y no inventes hechos. "
        "Devuelve JSON con estado_identificado, causa_registrada, accion_pendiente, evidencia_textual "
        "(cita literal contenida en el texto) y resumen_ciudadano. Texto:\n" + texto
    )
    try:
        response = requests.post(
            current_app.config["GEMMA_API_URL"],
            params={"key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}},
            timeout=25,
        )
        response.raise_for_status()
        raw = _texto_final(response.json())
        data = validar_respuesta(json.loads(raw), texto)
        data["modo"] = "real"
        return data
    except (requests.RequestException, KeyError, IndexError, json.JSONDecodeError, ValueError) as exc:
        current_app.logger.warning("Fallo controlado del proveedor de IA: %s", type(exc).__name__)
        raise AnalysisError("No fue posible analizar el texto en este momento. Inténtalo nuevamente.") from exc


def _respuesta_reglada_obra(obra, pregunta):
    texto = pregunta.lower()
    if "presupuesto" in texto:
        return (f"El presupuesto actualizado registrado es S/ {obra.presupuesto_actualizado:,.2f}."
                if obra.presupuesto_actualizado is not None else "El presupuesto no está registrado.")
    if "avance" in texto:
        return (f"El avance ejecutado registrado es {obra.avance_ejecutado}% y el programado "
                f"{obra.avance_programado}%.")
    if "retras" in texto or "parali" in texto:
        return (f"Se registran {obra.dias_retraso or 0} días de paralización. "
                f"Causa registrada: {obra.causa_registrada or 'No registrada'}.")
    return (f"La obra figura como {obra.estado}, pertenece a {obra.departamento} y está a cargo de "
            f"{obra.entidad}. No hay información registrada suficiente para responder algo más específico.")


def preguntar_sobre_obra(obra, pregunta):
    """Responde únicamente con los campos registrados de una obra."""
    api_key = current_app.config.get("GEMMA_API_KEY")
    if not api_key:
        return _respuesta_reglada_obra(obra, pregunta)

    campos = {
        "codigo_infobras": obra.codigo_infobras,
        "cui": obra.cui,
        "nombre": obra.nombre,
        "entidad": obra.entidad,
        "contratista": obra.contratista,
        "estado": obra.estado,
        "departamento": obra.departamento,
        "provincia": obra.provincia,
        "distrito": obra.distrito,
        "direccion": obra.direccion,
        "presupuesto_inicial": str(obra.presupuesto_inicial) if obra.presupuesto_inicial is not None else None,
        "presupuesto_actualizado": str(obra.presupuesto_actualizado) if obra.presupuesto_actualizado is not None else None,
        "avance_programado": str(obra.avance_programado) if obra.avance_programado is not None else None,
        "avance_ejecutado": str(obra.avance_ejecutado) if obra.avance_ejecutado is not None else None,
        "dias_paralizado": obra.dias_retraso,
        "causa_paralizacion": obra.causa_registrada,
        "comentarios": obra.comentarios,
        "fecha_consulta": str(obra.ultima_actualizacion),
        "fuente": obra.fuente,
    }
    prompt = (
        "INSTRUCCIÓN: entrega únicamente la respuesta final al ciudadano, sin repetir estas reglas, el JSON ni "
        "explicar tu proceso. Eres un asistente sobre obras públicas del Perú. Responde en español claro y en máximo "
        "180 palabras. Usa EXCLUSIVAMENTE el JSON proporcionado. Si el dato no está presente, di "
        "'No está registrado'. No inventes, no atribuyas culpables ni concluyas corrupción. Distingue "
        "paralización de retraso y recuerda que la información debe verificarse en INFOBRAS.\n"
        f"DATOS: {json.dumps(campos, ensure_ascii=False)}\nPREGUNTA: {pregunta}\nRESPUESTA FINAL:"
    )
    try:
        response = requests.post(
            current_app.config["GEMMA_API_URL"],
            params={"key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}],
                  "generationConfig": {"temperature": 0.2, "maxOutputTokens": 2000}},
            timeout=60,
        )
        response.raise_for_status()
        answer = _texto_final(response.json())
        if not answer:
            raise ValueError("Respuesta vacía")
        return answer[:2500]
    except (requests.RequestException, KeyError, IndexError, ValueError) as exc:
        current_app.logger.warning("Gemma no disponible para consulta de obra: %s", type(exc).__name__)
        return _respuesta_reglada_obra(obra, pregunta)