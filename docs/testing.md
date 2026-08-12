# Testing

Ejecución verificada el 11/08/2026 con Python 3.12.1: **23 PASS**, cobertura total **67%**, sin llamadas reales externas. Comando: `.\.venv\Scripts\python.exe -m pytest` (salida 0, 3.12 s).

| ID | Historia | Requisito | Precondición | Pasos/datos | Esperado | Obtenido | Estado | Evidencia |
|---|---|---|---|---|---|---|---|---|
| UT-ETL-01 | Transversal | normalizar texto | deps | ejecutar prueba con tildes/espacios | encabezado/texto limpio | Conforme | PASS | `pytest` |
| UT-ETL-02 | Transversal | moneda/fecha | deps | valores 1234.5 y fecha | formato PE | Conforme | PASS | `pytest` |
| UT-ETL-03 | Transversal | números | deps | moneda y texto inválido | Decimal/NULL | Conforme | PASS | `pytest` |
| UT-DOM-01 | US02 | diferencia | BD demo | 61.2 - 78.5 | -17.3 | -17.30 | PASS | `pytest` |
| UT-DOM-02 | US01 | búsqueda/filtros | BD demo | agua+Paralizada | una coincidencia | Una coincidencia | PASS | `pytest` |
| UT-DOM-03 | US01 | orden | BD demo | presupuesto desc | mayor primero | Conforme | PASS | `pytest` |
| UT-BOT-01 | US04 | cercanía | coordenadas demo | calcular desde Cusco | máximo 3 ordenadas | Conforme | PASS | `pytest` |
| UT-BOT-02 | US04 | pregunta | obra demo | 501 caracteres | rechazo | Rechazado | PASS | `pytest` |
| UT-AI-01 | US03 | validar entrada | ninguna | vacío/corto/30/8001 | errores correctos | Conforme | PASS | `pytest` |
| UT-AI-02 | US03 | validar Gemma | texto local | evidencia válida/inventada | aceptar/rechazar | Conforme | PASS | `pytest` |
| IT-01 | US01 | GET `/` | app test | GET | 200 | 200 | PASS | `pytest` |
| IT-02 | US01 | GET `/obras` y datos | BD demo | GET con filtros | 200/coincidencia | Conforme | PASS | `pytest` |
| IT-03 | US02 | GET detalle | BD demo | `/obras/1` | 200 | 200 | PASS | `pytest` |
| IT-04 | US02 | inexistente | BD demo | `/obras/99999` | 404 | 404 | PASS | `pytest` |
| IT-05 | US03 | POST API sin clave | demo | texto válido | 200/demo | 200/demo | PASS | `pytest` |
| IT-06 | US03 | textos inválidos | demo | texto corto/no JSON | 400/415 | 400/415 | PASS | `pytest` |
| IT-07 | US03 | fallo proveedor | mock | proveedor falla | 502 controlado | 502 | PASS | `pytest` |
| IT-08 | Transversal | fallo PostgreSQL/Neon | mock | consulta falla | 500, sin demo silencioso | 500 | PASS | `pytest` |
| AT-US01 | US01 | aceptación catálogo | BD demo | combinar región/orden | tarjetas y enlace | Conforme | PASS | `pytest` |
| AT-US02 | US02 | aceptación detalle | BD demo | abrir obra | fuente/simulación | Conforme | PASS | `pytest` |
| AT-US03 | US03 | aceptación evidencia | demo | analizar texto | cita pertenece | Conforme | PASS | `pytest` |
| AT-US04 | US04 | aceptación cercanía | demo | consultar ubicación | ≤3 obras | Conforme | PASS | `pytest` |

Las llamadas Gemma, Telegram y Neon están excluidas; se usan modo local/mocks. La verificación manual pendiente incluye responsive, teclado, lector de pantalla, compartir y conversación real sólo cuando el responsable aporte credenciales.
