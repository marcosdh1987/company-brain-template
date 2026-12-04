# Informe de decisión: ¿renovamos el contrato mayorista de fibra con FibraNorte Demo o migramos?

> Ejemplo sintético, generado con `decision_brief`. Las cifras son ficticias.

| Decidir | Quién decide | Antes de | Reversibilidad |
|---|---|---|---|
| Renovar, renovar con contraoferta o migrar a un segundo proveedor | Marta Ibáñez, gerencia general | 2026-11-30 | Baja: el contrato es a 24 meses |

## Por qué ahora

El contrato vence el 2026-12-31. Sin una decisión comunicada antes del 30 de
noviembre, se renueva en las condiciones de la propuesta recibida el
2026-10-28 (CONFIRMED, DEC-005).

## Qué condiciona esta decisión

- **DEC-005** (PENDING): es la decisión que este informe prepara.
- **OBJ-003** (CONFIRMED): renovar o reemplazar sin un aumento unitario mayor
  al 5%.
- **Prioridad 1** de la gerencia desde el 2026-11-02.
- La etapa 2 de Valle Verde (OBJ-001) depende de la capacidad troncal: una
  migración en pleno despliegue suma un riesgo operativo.

## Alternativas

| | A. Renovar como viene | B. Renovar con contraoferta | C. Migrar al segundo proveedor | No decidir |
|---|---|---|---|---|
| Requiere | Firmar | Contraoferta (ACT-002) y una ronda más | Migración de enlaces troncales | Nada |
| Costo | Aumento unitario del 9% (propuesta del 28 de octubre) | Por conocer: se pidió un tope del 5% | Precio unitario 3% menor al actual (cotización del 11 de noviembre), más el costo de migración, no disponible | Igual que A |
| Riesgo principal | Incumple OBJ-003 | Que la contraoferta no llegue antes del 30 | Cortes durante la migración, en pleno despliegue | Renovación automática |
| Evidencia | CONFIRMED: propuesta recibida | PENDING VALIDATION: sin respuesta todavía | PENDING VALIDATION: cotización no vinculante | CONFIRMED: cláusula de renovación |

## Recomendación, no una decisión

**B, con C como alternativa creíble.** Usar la cotización del segundo
proveedor para pedir a FibraNorte Demo un tope del 5%, con fecha límite el 25
de noviembre. Si la contraoferta no llega o supera ese tope, pasar a C con una
migración por etapas que empiece después del hito de marzo de Valle Verde.

Razonamiento (INFERRED): B cumple OBJ-003 sin sumar riesgo operativo durante
el despliegue. C es más barata por unidad, pero su costo total no se conoce.

## Qué cambiaría la recomendación

- Que el costo de migración resulte bajo y pueda hacerse sin cortes: C pasa
  adelante.
- Que FibraNorte Demo no responda antes del 25: queda C, o A con un plazo más
  corto.

## Información que falta

| Falta | Bloquea la decisión | Quién la tiene |
|---|---|---|
| Contraoferta de FibraNorte Demo | Sí | Diego Farías (ACT-002) |
| Costo y plazo de una migración | Sí, para elegir C | Operaciones y Soporte técnico |
| Penalidad por rescisión anticipada en C | No | Administración, en el contrato |

## Próximo paso

Pedir a Operaciones una estimación del costo de migración antes del 24 de
noviembre. Cuando decidas, se registra con `record_decision`, que actualiza
DEC-005 y cita este informe.

## Fuentes

| Fuente | Estado | Actualidad |
|---|---|---|
| Decisiones | leído | DEC-005, 2026-11-02 |
| Objetivos y prioridades | leídos | 2026-11-09 |
| Compromisos | leído | 2026-11-13 |
| mail | leído (propuesta del 28 de octubre y cotización del 11 de noviembre) | hoy |
| erp | no leído | fuente planificada: los importes absolutos no se verificaron |

Lo que no pude verificar: los importes absolutos del contrato y la cláusula de
rescisión.

¿Te sirvió? (útil / útil en parte / no útil / incorrecto)
