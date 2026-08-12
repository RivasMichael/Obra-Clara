"""Modelo inicial de obras."""
from alembic import op
import sqlalchemy as sa
revision="20260811_01"; down_revision=None; branch_labels=None; depends_on=None

def upgrade():
    op.create_table("obras",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("codigo_infobras",sa.String(40),nullable=False),sa.Column("cui",sa.String(30)),sa.Column("nombre",sa.String(300),nullable=False),sa.Column("entidad",sa.String(250),nullable=False),sa.Column("contratista",sa.String(250)),sa.Column("estado",sa.String(80),nullable=False),sa.Column("departamento",sa.String(100),nullable=False),sa.Column("provincia",sa.String(100)),sa.Column("distrito",sa.String(100)),sa.Column("direccion",sa.String(300)),sa.Column("presupuesto_inicial",sa.Numeric(16,2)),sa.Column("presupuesto_actualizado",sa.Numeric(16,2)),sa.Column("avance_programado",sa.Numeric(5,2)),sa.Column("avance_ejecutado",sa.Numeric(5,2)),sa.Column("dias_retraso",sa.Integer()),sa.Column("causa_registrada",sa.Text()),sa.Column("acciones_pendientes",sa.Text()),sa.Column("comentarios",sa.Text()),sa.Column("ultima_actualizacion",sa.Date(),nullable=False),sa.Column("latitud",sa.Numeric(10,7)),sa.Column("longitud",sa.Numeric(10,7)),sa.Column("coordenadas_simuladas",sa.Boolean(),nullable=False,server_default=sa.false()),sa.Column("fuente",sa.String(400),nullable=False),sa.Column("datos_simulados",sa.Boolean(),nullable=False,server_default=sa.false()),sa.Column("creado_en",sa.DateTime(timezone=True)),sa.UniqueConstraint("codigo_infobras",name="uq_obras_codigo_infobras"),sa.UniqueConstraint("cui"))
    op.create_index("ix_obras_codigo_infobras","obras",["codigo_infobras"]); op.create_index("ix_obras_estado_departamento","obras",["estado","departamento"]); op.create_index("ix_obras_ubicacion","obras",["departamento","provincia","distrito"]); op.create_index("ix_obras_nombre","obras",["nombre"])

def downgrade(): op.drop_table("obras")
