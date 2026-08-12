from flask import abort, jsonify, render_template, request

from app.analysis.gemma_service import AnalysisError, preguntar_sobre_obra
from app.extensions import db
from app.models import Obra
from app.obras import bp
from app.obras.services import buscar_obras


@bp.get("")
def catalogo():
    pagination = buscar_obras(request.args, paginar=True)
    estados = [x[0] for x in Obra.query.with_entities(Obra.estado).distinct().order_by(Obra.estado)]
    departamentos = [x[0] for x in Obra.query.with_entities(Obra.departamento).distinct().order_by(Obra.departamento)]
    return render_template("obras/catalogo.html", obras=pagination.items, pagination=pagination,
                           estados=estados, departamentos=departamentos, filtros=request.args)


@bp.get("/<int:obra_id>")
def detalle(obra_id):
    obra = db.session.get(Obra, obra_id)
    if obra is None:
        abort(404)
    timeline = [
        {"fecha": obra.ultima_actualizacion, "titulo": "Última actualización disponible", "detalle": obra.comentarios},
    ]
    return render_template("obras/detalle.html", obra=obra, timeline=timeline)


@bp.post("/<int:obra_id>/preguntar")
def preguntar(obra_id):
    obra = db.session.get(Obra, obra_id)
    if obra is None:
        abort(404)
    data = request.get_json(silent=True) or {}
    pregunta = str(data.get("pregunta", "")).strip()
    if not 3 <= len(pregunta) <= 500:
        return jsonify(error="La pregunta debe tener entre 3 y 500 caracteres."), 400
    try:
        return jsonify(respuesta=preguntar_sobre_obra(obra, pregunta))
    except AnalysisError as exc:
        return jsonify(error=str(exc)), 502