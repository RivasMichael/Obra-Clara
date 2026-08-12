from datetime import datetime, timezone
from decimal import Decimal

from app.extensions import db


class Obra(db.Model):
    __tablename__ = "obras"
    __table_args__ = (
        db.UniqueConstraint("codigo_infobras", name="uq_obras_codigo_infobras"),
        db.Index("ix_obras_estado_departamento", "estado", "departamento"),
        db.Index("ix_obras_ubicacion", "departamento", "provincia", "distrito"),
    )

    id = db.Column(db.Integer, primary_key=True)
    codigo_infobras = db.Column(db.String(40), nullable=False, index=True)
    cui = db.Column(db.String(30), unique=True, nullable=True, index=True)
    nombre = db.Column(db.String(300), nullable=False, index=True)
    entidad = db.Column(db.String(250), nullable=False)
    contratista = db.Column(db.String(250))
    estado = db.Column(db.String(80), nullable=False, index=True)
    departamento = db.Column(db.String(100), nullable=False, index=True)
    provincia = db.Column(db.String(100))
    distrito = db.Column(db.String(100))
    direccion = db.Column(db.String(300))
    presupuesto_inicial = db.Column(db.Numeric(16, 2))
    presupuesto_actualizado = db.Column(db.Numeric(16, 2))
    avance_programado = db.Column(db.Numeric(5, 2))
    avance_ejecutado = db.Column(db.Numeric(5, 2))
    dias_retraso = db.Column(db.Integer)
    causa_registrada = db.Column(db.Text)
    acciones_pendientes = db.Column(db.Text)
    comentarios = db.Column(db.Text)
    ultima_actualizacion = db.Column(db.Date, nullable=False)
    latitud = db.Column(db.Numeric(10, 7))
    longitud = db.Column(db.Numeric(10, 7))
    coordenadas_simuladas = db.Column(db.Boolean, nullable=False, default=False)
    fuente = db.Column(db.String(400), nullable=False)
    datos_simulados = db.Column(db.Boolean, nullable=False, default=False)
    creado_en = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    @property
    def diferencia_avance(self):
        if self.avance_programado is None or self.avance_ejecutado is None:
            return None
        return Decimal(self.avance_ejecutado) - Decimal(self.avance_programado)

    @property
    def nivel_alerta(self):
        retraso = self.dias_retraso or 0
        brecha = abs(min(self.diferencia_avance or 0, 0))
        if retraso >= 90 or brecha >= 20:
            return "Alta"
        if retraso >= 30 or brecha >= 10:
            return "Media"
        return "Baja"
