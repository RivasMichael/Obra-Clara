# Deployment

## Variables y Neon

Configure `SECRET_KEY`, `DATABASE_URL`, `USE_MOCK_DATA=false` y opcionalmente `GEMMA_API_KEY`; bot: `TELEGRAM_BOT_TOKEN`; ETL: `ETL_SOURCE`. En Neon cree proyecto/rol, copie la cadena PostgreSQL con SSL al entorno (no al repositorio) y ejecute `flask db upgrade`. Para cargar datos oficiales ejecute el ETL sólo tras validar el Excel.

## Render

Conecte GitHub, use `render.yaml` o: build `pip install -r requirements.txt && flask db upgrade`; start `gunicorn wsgi:application`. Añada variables en el panel y health-check `/`. No ejecute `seed-demo` en producción oficial. Un Cron Job puede ejecutar `python -m etl.main`; un Background Worker persistente, `python -m bot.main`.

## PythonAnywhere y WSGI

Cree virtualenv Python 3.12 compatible, instale requisitos y configure variables desde el panel/archivo protegido. En el WSGI agregue la raíz al `sys.path` e importe `application` desde `wsgi.py`. Recargue la app. PythonAnywhere puede requerir tarea programada para ETL; el bot necesita Always-on Task (plan compatible).

## Inicialización y verificación

```bash
flask db upgrade
flask seed-demo  # sólo demo explícito
gunicorn wsgi:application
pytest
```

Compruebe `/`, `/obras`, un detalle, `/analizar`, banner/modo, logs sin secretos y conexión Neon. En Windows local use `flask run` en lugar de Gunicorn.

## ETL y programación

`ETL_SOURCE` acepta ruta o URL estable/configurable; nunca se fija una URL fechada en código. Programe `python -m etl.main` con variables protegidas. Revise código de salida 0 y log de cantidad. Un fallo antes/durante publicación hace rollback y conserva la tabla principal.

## Bot

Obtenga token con BotFather, guárdelo como variable y ejecute un único worker de long polling. En producción prefiera servicio persistente. Revocar el token es el primer paso si se expone.

## Rollback

Reimplante el commit anterior; aplique `flask db downgrade <revision>` sólo si la migración es reversible y existe respaldo. Para datos, restaure snapshot/branch de Neon. No sustituya datos oficiales por demo durante una caída.

## Errores comunes

- `OperationalError`: revisar URL, SSL, allowlist y estado de Neon.
- tabla inexistente: `flask db upgrade`.
- 502 en análisis: clave/cuota/formato del proveedor.
- bot termina: token ausente o dos pollers simultáneos.
- ETL columnas faltantes: comparar encabezados normalizados con `REQUIRED`.
