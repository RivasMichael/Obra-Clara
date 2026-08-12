import pytest
from decimal import Decimal
from app.models import Obra
from app.obras.services import buscar_obras
from bot.services import obras_cercanas, responder_con_datos

def test_diferencia_avance(app):
    with app.app_context(): assert Obra.query.first().diferencia_avance == Decimal("-17.30")
def test_busqueda_filtros_y_orden(app):
    with app.test_request_context('/?q=agua&estado=Paralizada&orden=nombre'):
        found=buscar_obras(__import__('flask').request.args); assert len(found)==1 and found[0].estado=='Paralizada'
def test_orden_presupuesto(app):
    with app.test_request_context('/?orden=presupuesto'):
        found=buscar_obras(__import__('flask').request.args); assert found[0].presupuesto_actualizado >= found[-1].presupuesto_actualizado
def test_obras_cercanas_y_pregunta(app):
    with app.app_context():
        found=obras_cercanas(-13.53,-71.97); assert 1 <= len(found) <= 3; assert 'avance' in responder_con_datos(found[0][0],'¿Cuál es el avance?').lower()
def test_limite_pregunta(app):
    with app.app_context():
        with pytest.raises(ValueError): responder_con_datos(Obra.query.first(),'x'*501)
