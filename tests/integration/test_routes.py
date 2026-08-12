def test_inicio(client): assert client.get('/').status_code == 200
def test_catalogo_y_datos(client):
    response=client.get('/obras?q=agua&estado=Paralizada'); assert response.status_code==200 and 'Rehabilitación'.encode() in response.data
def test_detalle(client): assert client.get('/obras/1').status_code==200
def test_obra_inexistente(client): assert client.get('/obras/99999').status_code==404
def test_analizador_demo(client):
    response=client.post('/api/analizar',json={'texto':'La obra está paralizada debido a una causa técnica registrada.'}); assert response.status_code==200 and response.json['resultado']['modo']=='demostrativo'
def test_textos_invalidos(client): assert client.post('/api/analizar',json={'texto':'muy corto'}).status_code==400
def test_tipo_invalido(client): assert client.post('/api/analizar',data='texto').status_code==415
def test_fallo_proveedor(client,app,mocker):
    from requests import RequestException
    app.config['GEMMA_API_KEY']='fake'; mocker.patch('app.analysis.gemma_service.requests.post',side_effect=RequestException('fallo simulado'))
    response=client.post('/api/analizar',json={'texto':'Texto suficientemente largo para activar el proveedor configurado.'}); assert response.status_code==502

def test_fallo_base_datos_no_activa_demo_silencioso(client, app, mocker):
    from sqlalchemy.exc import OperationalError
    mocker.patch('sqlalchemy.orm.Query.count', side_effect=OperationalError('consulta', {}, Exception('Neon no disponible')))
    app.config['PROPAGATE_EXCEPTIONS'] = False
    response = client.get('/')
    assert response.status_code == 500
    assert b'No pudimos completar la solicitud' in response.data
