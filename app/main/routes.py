from flask import render_template, request
from sqlalchemy import desc, func

from app.extensions import db
from app.main import bp
from app.models import Obra


@bp.get("/")
def index():
    stats = {
        "total": Obra.query.count(),
        "presupuesto": db.session.query(func.sum(Obra.presupuesto_actualizado)).scalar() or 0,
        "alertas": Obra.query.filter(Obra.dias_retraso >= 30).count(),
    }
    destacadas = Obra.query.order_by(Obra.dias_retraso.desc()).limit(3).all()
    departamentos = (db.session.query(Obra.departamento, func.count(Obra.id).label("total"))
                     .group_by(Obra.departamento).order_by(desc("total")).all())
    return render_template("main/index.html", stats=stats, destacadas=destacadas,
                           departamentos=departamentos, q=request.args.get("q", ""))