# Elaboration — arquitectura

## Arquitectura, componentes y decisiones

Application Factory crea Flask, SQLAlchemy y Alembic; Blueprints `main`, `obras` y `analysis` aíslan navegación, dominio y API. Jinja renderiza en servidor; JavaScript sólo mejora análisis/gráfico. PostgreSQL/Neon es producción; SQLite se activa únicamente sin `DATABASE_URL`. El bot y ETL son procesos independientes que reutilizan modelo/configuración.

La entidad `Obra` usa `codigo_infobras` como identificador estable único y CUI único cuando existe. Para duplicados ETL se conserva el registro con `ultima_actualizacion` más reciente; el orden estable se obtiene antes de `drop_duplicates(keep="last")`.

```mermaid
flowchart LR
 C[Ciudadanía] --> W[Flask ObraClara]
 C --> T[Telegram / Vigía Público]
 W --> DB[(Neon o SQLite)]
 W --> G[API Gemma]
 T --> DB
 E[Fuente Excel] --> ETL[ETL programado] --> DB
```

```mermaid
flowchart TB
 Factory[Application Factory] --> Main[Blueprint main]
 Factory --> Obras[Blueprint obras]
 Factory --> AI[Blueprint analysis]
 Obras --> Model[Modelo Obra]
 Main --> Model
 AI --> Gemma[GemmaService]
 Model --> SQLA[SQLAlchemy]
```

## Flujo web y Gemma

GET renderiza catálogo/detalle; filtros GET se limitan y validan en servidor. POST JSON valida longitud, llama al servicio sólo desde Flask, valida claves y evidencia literal, o entrega demo identificado.

```mermaid
sequenceDiagram
 participant U as Usuario
 participant F as Flask API
 participant V as Validador
 participant G as Gemma
 U->>F: POST /api/analizar
 F->>V: texto 30–8000
 alt clave disponible
  F->>G: prompt restrictivo
  G-->>F: JSON
  F->>V: estructura + evidencia literal
 else sin clave
  F->>F: reglas demostrativas
 end
 F-->>U: resultado + advertencia
```

## Flujo del bot

```mermaid
sequenceDiagram
 participant U as Ciudadano
 participant B as Vigía Público
 participant D as Base de datos
 U->>B: /start y ubicación
 B->>D: obras con coordenadas
 D-->>B: registros
 B-->>U: hasta 3 + distancia referencial
 U->>B: selección y pregunta
 B->>D: datos de la obra
 B-->>U: respuesta limitada a datos
 Note over B: ubicación sólo vive durante el handler
```

## Flujo ETL

```mermaid
flowchart LR
 A[Excel local o URL configurable] --> B{Existe y abre}
 B --> C[Normalizar encabezados]
 C --> D[Validar requeridos]
 D --> E[Limpiar y descartar inválidos]
 E --> F[Más reciente por código]
 F --> G[obras_staging]
 G --> H{Transacción}
 H --> I[Publicar en obras]
 H -->|error| J[Rollback: conservar principal]
```

## Modelo de datos

```mermaid
erDiagram
 OBRA {
  int id PK
  string codigo_infobras UK
  string cui UK
  string nombre
  string estado
  string departamento
  decimal presupuesto_actualizado
  decimal avance_programado
  decimal avance_ejecutado
  int dias_retraso
  date ultima_actualizacion
  string fuente
  boolean datos_simulados
 }
```

## Neon, seguridad, privacidad y errores

Neon se configura con `DATABASE_URL`; `pool_pre_ping` detecta conexiones rotas. No existe sustitución silenciosa: demo requiere ausencia deliberada de URL y presenta banner. La clave Gemma y token Telegram permanecen en entorno. Se limita contenido/tamaño, parametrizan consultas ORM, escapa Jinja, no se registran documentos ni ubicaciones. Errores 404/500 y 400/415/502 dan mensajes controlados.

## Accesibilidad y estrategia demostrativa

HTML semántico, salto a contenido, labels, foco, teclado, `role=alert/status`, alternativa textual del gráfico y contraste. Datos demo tienen `datos_simulados`, fuente explícita y coordenadas simuladas; IA demo tiene `modo=demostrativo`. Nunca se presentan como oficiales.
