# Uso responsable de IA

Gemma recibe desde Flask fragmentos de 30–8,000 caracteres y debe devolver JSON con estado, causa, acción, evidencia literal y resumen. El prompt ordena usar sólo el texto, no determinar culpables, no acusar ni afirmar corrupción. La salida se valida por estructura y pertenencia exacta de evidencia; respuestas inválidas o errores devuelven 502 comprensible.

Riesgos: alucinación, simplificación excesiva, prompt injection y exposición de datos. Mitigaciones: alcance cerrado, JSON, evidencia literal, límites, advertencia permanente, prohibición de datos personales, secreto en servidor y ausencia de documento completo en logs. El resultado no sustituye fuente oficial.

Sin `GEMMA_API_KEY`, reglas simples generan un resultado identificado como demostrativo. No se simula una llamada real. Limitaciones: una cita literal no garantiza interpretación correcta y el demo no comprende semántica compleja.

## Registro de IA durante el desarrollo

Se utilizó asistencia generativa para diseñar estructura, borradores de código, pruebas y documentación. Todo resultado verificable debe quedar respaldado por comandos consignados en `testing.md`; decisiones de producto permanecen en los cuatro requisitos aprobados. No se introdujeron claves ni datos personales.
