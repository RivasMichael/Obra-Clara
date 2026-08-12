from flask import jsonify, render_template, request

from app.analysis import bp
from app.analysis.gemma_service import AnalysisError, analizar_texto
from app.analysis.validators import validar_texto


@bp.get("/analizar")
def page():
    return render_template("analysis/analizar.html")


@bp.post("/api/analizar")
def api():
    if not request.is_json:
        return jsonify(error="Se requiere contenido JSON."), 415
    texto = request.get_json(silent=True) or {}
    texto = texto.get("texto", "")
    error = validar_texto(texto)
    if error:
        return jsonify(error=error), 400
    try:
        resultado = analizar_texto(texto.strip())
        return jsonify(resultado=resultado, advertencia="Resultado orientativo: verifique siempre con la fuente oficial.")
    except AnalysisError as exc:
        return jsonify(error=str(exc)), 502
