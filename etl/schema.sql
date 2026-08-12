gCREATE INDEX IF NOT EXISTS ix_obras_codigo_infobras ON obras (codigo_infobras);
CREATE INDEX IF NOT EXISTS ix_obras_estado_departamento ON obras (estado, departamento);
CREATE INDEX IF NOT EXISTS ix_obras_ubicacion ON obras (departamento, provincia, distrito);
