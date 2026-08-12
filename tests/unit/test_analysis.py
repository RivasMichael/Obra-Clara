import pytest
from app.analysis.validators import validar_respuesta, validar_texto

def test_validacion_analizador(): assert validar_texto('') and validar_texto('corto') and validar_texto('x'*30) is None and validar_texto('x'*8001)
def test_validacion_respuesta_gemma():
    text='La obra está paralizada debido a lluvias registradas.'
    data={'estado_identificado':'Paralizada','causa_registrada':'Lluvias','accion_pendiente':'No registrada','evidencia_textual':'debido a lluvias registradas','resumen_ciudadano':'Requiere revisión'}
    assert validar_respuesta(data,text)['estado_identificado']=='Paralizada'
    data['evidencia_textual']='inventado'
    with pytest.raises(ValueError): validar_respuesta(data,text)
