# ObraClara · Vigía Público

Plataforma universitaria Flask que hace consultables obras públicas del Perú, muestra presupuesto/avance/retraso con trazabilidad y explica fragmentos técnicos responsablemente. Resuelve la dificultad de encontrar y comprender datos dispersos; no denuncia, acusa ni sustituye registros oficiales.

## Alcance e historias

El núcleo contiene exactamente: US01 buscar/explorar; US02 consultar detalle/evidencia; US03 analizar texto técnico; US04 consultar hasta tres obras cercanas mediante Vigía Público. No incluye cuentas, pagos ni administración.

## Tecnologías y arquitectura

Python 3.12, Flask Factory/Blueprints, Jinja2/Bootstrap 5/Chart.js, SQLAlchemy/Alembic, PostgreSQL-Neon o SQLite demo, pandas/openpyxl ETL, API Gemma desde servidor, `python-telegram-bot` y pytest. Flask sirve `main`, `obras` y `analysis`; bot y ETL son procesos separados.

## Estructura

`app/` aplicación/modelos/plantillas; `bot/` Vigía Público; `etl/` importación transaccional; `migrations/` esquema; `tests/` unitarias/integración/aceptación; `docs/` artefactos VUP; `run.py` desarrollo; `wsgi.py` producción.

## Requisitos e instalación

Python 3.12, Git y, para producción, PostgreSQL/Neon. No se necesitan credenciales para demo.

PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
Copy-Item .env.example .env
$env:FLASK_APP="run.py"
flask db upgrade
flask seed-demo
flask run
```

Unix:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
export FLASK_APP=run.py
flask db upgrade
flask seed-demo
flask run
```

Abra `http://127.0.0.1:5000`. `flask seed-demo` es idempotente.

## Variables y bases de datos

Copie `.env.example`; genere `SECRET_KEY`. Si `DATABASE_URL` está vacío se usa `instance/obraclara.db` y `USE_MOCK_DATA=true`. En Neon cree una base, copie su URL PostgreSQL con SSL a `DATABASE_URL`, marque `USE_MOCK_DATA=false` y ejecute `flask db upgrade`. Una caída de Neon produce error visible; nunca activa datos simulados silenciosamente.

## Pruebas

```bash
pytest
pytest --cov=app --cov=bot --cov=etl
```

No llaman a Gemma, Telegram ni Neon. Consulte resultados reales en `docs/testing.md`.

## ETL

Prepare Excel con encabezados documentados por el modelo y establezca `ETL_SOURCE` (ruta o URL actualizable) y `DATABASE_URL`:

```powershell
$env:ETL_SOURCE="C:\datos\obras.xlsx"
python -m etl.main
```

```bash
export ETL_SOURCE=/datos/obras.xlsx
python -m etl.main
```

Valida, normaliza, conserva el registro más reciente por código, publica desde staging en transacción y devuelve código no cero al fallar. Prográmelo como Render Cron Job, tarea de PythonAnywhere o scheduler compatible.

## Gemma

Defina `GEMMA_API_KEY` sólo en el entorno; la clave jamás llega al navegador. `GEMMA_API_URL` permite actualizar modelo/endpoint sin editar código. Sin clave funciona demo identificado. Véase `docs/ai-usage.md`.

## Telegram y bot

Cree `@VigiaPublicoBot` (o nombre disponible) con BotFather, copie el token a `TELEGRAM_BOT_TOKEN` y ejecute:

```bash
python -m bot.main
```

Usa long polling; necesita proceso persistente/Render Background Worker o Always-on Task. No almacena ubicaciones y las distancias con coordenadas demo son referenciales.

## GitHub

```bash
git init
git add .
git commit -m "feat: proyecto universitario ObraClara"
git branch -M main
git remote add origin <URL_DEL_REPOSITORIO>
git push -u origin main
```

Revise antes que `.env`, bases y Excel no estén incluidos.

## Despliegue Render/PythonAnywhere y WSGI

Render puede leer `render.yaml`; configure secretos, conecte GitHub y use `gunicorn wsgi:application`. En PythonAnywhere apunte el archivo WSGI al repositorio e importe `application` desde `wsgi.py`. Ejecute migraciones antes de servir. Neon aloja PostgreSQL; ETL requiere scheduler y bot un worker persistente. Pasos, rollback y diagnóstico: `docs/deployment.md`.

## Datos, seguridad y limitaciones

Los cuatro registros iniciales son ficticios, llevan bandera, fuente y coordenadas simuladas. `NULL` se muestra como “No registrado”. La aplicación escapa HTML, limita entradas, usa ORM, conserva secretos en entorno y evita logs de documentos/ubicaciones/URL. La IA puede equivocarse; la cercanía depende de coordenadas y el ETL depende del esquema de origen. No se ofrece garantía de actualidad oficial.

## Uso académico y VUP

El repositorio evidencia Inception, Elaboration, Construction, Testing y Deployment con trazabilidad en `docs/`. Está dimensionado para una iteración universitaria aproximada de una semana y debe adaptarse/revalidarse antes de uso público real.
