from sqlalchemy import asc, desc, or_

from app.models import Obra

SORTS = {
    "retraso": desc(Obra.dias_retraso),
    "presupuesto": desc(Obra.presupuesto_actualizado),
    "avance": desc(Obra.avance_ejecutado),
    "nombre": asc(Obra.nombre),
}


def buscar_obras(args, paginar=False):
    query = Obra.query
    texto = args.get("q", "").strip()[:200]
    estado = args.get("estado", "").strip()[:80]
    departamento = args.get("departamento", "").strip()[:100]
    orden = args.get("orden", "retraso")
    if texto:
        patron = f"%{texto}%"
        query = query.filter(or_(Obra.nombre.ilike(patron), Obra.cui.ilike(patron),
                                 Obra.codigo_infobras.ilike(patron), Obra.departamento.ilike(patron),
                                 Obra.provincia.ilike(patron), Obra.distrito.ilike(patron)))
    if estado:
        query = query.filter(Obra.estado == estado)
    if departamento:
        query = query.filter(Obra.departamento == departamento)
    ordered = query.order_by(SORTS.get(orden, SORTS["retraso"]), Obra.id)
    if not paginar:
        return ordered.all()
    page = max(args.get("page", 1, type=int), 1)
    return ordered.paginate(page=page, per_page=24, error_out=False)