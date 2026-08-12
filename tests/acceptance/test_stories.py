def test_us01_buscar_combinar_y_abrir(client): assert b'Ver detalle' in client.get('/obras?departamento=Cusco&orden=avance').data
def test_us02_detalle_con_fuente(client):
    data=client.get('/obras/1').data; assert b'Fuente:' in data and b'Datos simulados' in data
def test_us03_evidencia_del_texto(client):
    text='La obra se encuentra retrasada por falta de materiales según el reporte.'; result=client.post('/api/analizar',json={'texto':text}).json['resultado']; assert result['evidencia_textual'] in text
def test_us04_hasta_tres_obras(app):
    from bot.services import obras_cercanas
    with app.app_context(): assert len(obras_cercanas(-12,-77)) <= 3
