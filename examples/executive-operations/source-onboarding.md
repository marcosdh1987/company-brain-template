# Incorporación progresiva de fuentes (ejemplo sintético)

Cómo TeleCampo Demo S.A. fue sumando fuentes, una por vez, y qué ganó cada
resultado con cada una. Ninguna fuente se conectó sin un responsable y, cuando
hizo falta, sin una decisión registrada. El estado actual es el de
[`proactive/proactive.config.json`](proactive/proactive.config.json).

| Semana | Fuente | Cómo | Autorización | Qué cambió en los resultados |
|---|---|---|---|---|
| 0 | Ninguna | La gerencia cuenta su día en la sesión | DEC-001, DEC-002 | El resumen diario sale solo con lo que la gerencia dice. Sirve, y no persiste |
| 1 | Calendario | Conector nativo, solo lectura | DEC-003 | El resumen trae la agenda. La preparación parte del evento real |
| 1 | Documentos de gerencia | Conector nativo, solo lectura | DEC-003 | La consulta de contexto encuentra actas y presentaciones |
| 2 | Registros del cerebro | El repositorio, con una persona que lo administra | DEC-001 | Aparecen compromisos, riesgos y decisiones. El seguimiento persiste entre sesiones |
| 3 | Correo | Conector nativo, solo lectura, envío bloqueado | DEC-003 | El resumen detecta lo que espera respuesta. Los borradores no se envían |
| 4 | Mesa de ayuda | Exportación semanal agregada, a mano | Jefatura de soporte técnico | Los indicadores de reincidencia y de tickets tienen lectura semanal |
| Planificado | CRM | Servidor MCP aprobado, solo lectura | Falta la gerencia comercial | La preparación de reuniones sumaría el estado de la cuenta |
| Planificado | ERP | Reporte programado de solo lectura | Falta Administración | Los importes dejarían de figurar como "no verificado" |
| Planificado | Monitoreo de red | API, solo disponibilidad agregada | Falta Soporte técnico | La disponibilidad tendría lectura semanal |

## Lo que muestra esta tabla

- **Se empieza sin nada conectado.** La semana 0 ya entrega un resumen útil.
- **Cada fuente entra por el escalón más simple que sirve.** Conector nativo
  antes que un desarrollo; una exportación manual antes que una integración.
- **Una fuente manual prueba el valor.** La mesa de ayuda se exporta a mano. Si
  el indicador se usa todas las semanas, recién entonces vale la pena
  automatizarla.
- **Las tres fuentes planificadas explican tres vacíos visibles** en los
  resultados de ejemplo: el importe del contrato mayorista, el estado de las
  cuentas y la disponibilidad semanal figuran como "no verificado".
- **Nada corre solo.** Con cinco fuentes conectadas, el nivel de proactividad
  sigue en 1: todo se pide en la sesión.

## Qué habría que decidir para el paso siguiente

Programar el resumen diario pediría, en este orden: tres ejecuciones manuales
útiles registradas, un entorno de ejecución declarado con su responsable, una
decisión aceptada que lo apruebe, y subir el nivel de proactividad a 2. El
contrato está en `docs/proactive/automations.md` de la plantilla.
