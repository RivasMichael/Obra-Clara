# Inception — ObraClara

## Idea, problema y visión

ObraClara convierte registros dispersos y técnicos de obras públicas peruanas en consultas comprensibles, siempre mostrando fecha, naturaleza y fuente. La visión es que un ciudadano ubique señales relevantes sin confundir una explicación con evidencia oficial.

## Usuarios y stakeholders

Usuarios primarios: ciudadanía, estudiantes y periodistas de datos. Stakeholders: universidad, equipo desarrollador, entidades productoras de datos, proveedores Neon/Gemma/Telegram y responsables de despliegue.

## Alcance y fuera de alcance

Incluye catálogo, detalle, analizador técnico, bot de cercanía, ETL, PostgreSQL/SQLite, pruebas y despliegue. Quedan fuera autenticación, pagos, denuncias, acusaciones, panel administrativo, predicción de corrupción, geolocalización persistente y edición web.

## Requisitos funcionales

- RF01 buscar por nombre, CUI, INFOBRAS o ubicación; filtrar por estado/región y ordenar.
- RF02 presentar ficha, brecha de avance, retraso, fuente, evidencia y línea de tiempo disponible.
- RF03 analizar texto de 30–8,000 caracteres en JSON respaldado por evidencia literal.
- RF04 mostrar hasta tres obras cercanas y responder preguntas de hasta 500 caracteres.
- RF05 importar Excel validado mediante publicación transaccional.

## Requisitos no funcionales

- RNF01 responsive, HTML semántico, foco visible, teclado, contraste y alertas accesibles.
- RNF02 secretos sólo en variables de entorno y logs sin texto completo, ubicación ni URL de BD.
- RNF03 respuestas controladas ante fallos externos; pruebas sin llamadas reales.
- RNF04 Python/Flask mantenible mediante Factory y Blueprints; UTF-8.
- RNF05 trazabilidad de fuente y distinción visible entre datos reales y simulados.

## Historias de usuario (exactamente cuatro)

### US01 — Buscar y explorar obras públicas

Como ciudadano, quiero buscar, filtrar y ordenar obras públicas para encontrar proyectos según nombre, código, ubicación, estado, presupuesto, avance o retraso.

Aceptación: catálogo responsive; búsqueda por nombre/CUI/INFOBRAS/ubicación; filtros estado/región combinables; orden por retraso/presupuesto/avance/nombre; conteo, limpiar, vacío, tarjetas con fuente y enlace al detalle.

### US02 — Consultar el detalle y evidencia de una obra

Como ciudadano, quiero consultar una obra para comprender estado, presupuesto, avance, retrasos y evidencia.

Aceptación: identidad, ubicación, entidad/contratista, alerta, presupuestos, avances y diferencia, días, vistas ciudadana/técnica, causas/acciones sin inventar, evidencia/línea temporal disponible, `No registrado`, 404 y señal de simulación.

### US03 — Analizar información técnica con IA

Como ciudadano, quiero analizar un fragmento técnico para obtener una explicación estructurada y respaldada.

Aceptación: entrada 30–8,000; vacío rechazado; carga y errores; estado, causa, acción, evidencia literal y resumen; sin invenciones; advertencia; clave en servidor y modo demostrativo identificado.

### US04 — Consultar obras cercanas con Vigía Público

Como ciudadano, quiero compartir ubicación para consultar hasta tres obras cercanas y preguntar por una seleccionada.

Aceptación: `/start`, solicitud de ubicación, tarjetas con identidad/estado/avance, selección/detalle, preguntas ≤500, respuestas limitadas a datos, errores controlados, token externo, distancias simuladas identificadas y ubicación no persistida.

## Priorización

MoSCoW: Must US01–US04, trazabilidad, demo y pruebas; Should ETL programable y accesibilidad; Could mejorar estilo; Won't incluye todo lo declarado fuera de alcance.

## Riesgos, supuestos y restricciones

Riesgos: cambios de esquema fuente, indisponibilidad Neon/proveedor, alucinación y coordenadas incompletas. Mitigaciones: validación, transacción, errores explícitos, evidencia literal y demo señalada. Se supone Excel accesible y permisos de despliegue. Restricciones: una semana, Flask obligatorio, cuatro historias, presupuesto académico y sin credenciales en Git.

## Glosario

CUI: Código Único de Inversiones. INFOBRAS: código del sistema de obras. ETL: extracción, transformación y carga. Brecha: avance ejecutado menos programado. Modo demo: datos/reglas locales no oficiales. VUP: proceso iterativo guiado por requisitos y verificación.

## Matriz de trazabilidad

| Historia | Requisitos | Código | Pruebas |
|---|---|---|---|
| US01 | RF01, RNF01/05 | `obras/routes.py`, `services.py`, `catalogo.html` | UT-DOM-02/03, IT-02, AT-US01 |
| US02 | RF02, RNF05 | `models/obra.py`, `detalle.html` | UT-DOM-01, IT-03/04, AT-US02 |
| US03 | RF03, RNF02/03 | `analysis/*`, `analysis.js` | UT-AI-01/02, IT-05/06/07, AT-US03 |
| US04 | RF04, RNF02/03 | `bot/main.py`, `bot/services.py` | UT-BOT-01/02, AT-US04 |
| Transversal | RF05 | `etl/*` | UT-ETL-01/02/03 |
