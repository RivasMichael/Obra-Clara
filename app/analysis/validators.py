REQUIRED_KEYS = {"estado_identificado", "causa_registrada", "accion_pendiente", "evidencia_textual", "resumen_ciudadano"}


def validar_texto(texto):
    if not isinstance(texto, str) or not texto.strip():
        return "El texto es obligatorio."
    length = len(texto.strip())
    if length < 30:
        return "El texto debe tener al menos 30 caracteres."
    if length > 8000:
        return "El texto no puede superar 8,000 caracteres."
    return None


def validar_respuesta(data, texto_original):
    if not isinstance(data, dict) or not REQUIRED_KEYS.issubset(data):
        raise ValueError("La respuesta de IA no tiene la estructura esperada.")
    evidencia = data.get("evidencia_textual")
    if not isinstance(evidencia, str) or evidencia not in texto_original:
        raise ValueError("La evidencia no pertenece al texto proporcionado.")
    return {key: str(data[key])[:2000] for key in REQUIRED_KEYS}
