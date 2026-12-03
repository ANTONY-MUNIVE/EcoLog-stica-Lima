# Artefactos Jira — Cierre de sprints y del alcance

**Versión:** 1.1.0  
**Fecha de actualización:** 02/12/2026 (America/Lima)  
**Fuente:** consulta directa de Jira (proyecto ECL, board 3, campo Story Points `customfield_10037`) el 02/12/2026.

Esta versión complementa la [línea base V_1_0_0](<02 Artefactos Jira V_1_0_0.md>) y la [adenda del Sprint 1 V_1_0_1](<02 Artefactos Jira V_1_0_1.md>). No sustituye sus tablas ni sus capturas. Registra cómo terminaron los sprints y la línea base de 115 SP.

## Sprints del proyecto

| Sprint (ID Jira) | Fechas en Jira | Cerrado en Jira | Elementos con último sprint en él | SP finalizados (todos) | SP de la línea base finalizados |
|---|---|---|---|---:|---:|
| Sprint 1 - Base Operativa (4) | 11/09 al 02/10/2026 (fin reprogramado, ver V_1_0_1) | 08/10/2026 | 6 | 28 | 28 |
| Sprint 2 - GestiónOrt y ExpV (37) | 08/10 al 23/10/2026 | 25/10/2026 | 5 | 27 | 27 |
| Sprint 3 - Calidad y Seguridad (38) | 26/10 al 30/10/2026 | 03/11/2026 | 9 | 23 (17 dentro del sprint, según el informe de velocidad; ECL-77 y ECL-78, 6 SP, se cerraron el 25/10, antes del inicio) | 5 |
| Sprint 4 - Rutas y Cierre MVP (39) | 04/11 al 20/11/2026 | 25/11/2026 | 44 | 116 | 39 |
| Sprint 5 - Cierre del proyecto (72) | 25/11 al 04/12/2026 | Activo al corte; se cierra después de la sustentación | 16 | 14 de 40 al 02/12 | 5 |
| **Total** |  |  | **80** | **208** | **104 de 115** |

Los elementos se cuentan en el último sprint donde estuvieron, sin subtareas. Por ejemplo, ECL-68 pasó del Sprint 3 al 4 y cuenta en el 4, y ECL-103 pasó del Sprint 4 al 5 y cuenta en el 5. Los SP del Sprint 5 suben cuando se integran los documentos de cierre (ECL-128 a ECL-136) y el video (ECL-135).

Radiadores generados con los informes de Jira (burndown por sprint, burnup y velocidad): `python scripts/radiadores_jira.py` con [jira-informes.json](<../04 Cierre/datos/jira-informes.json>). Las imágenes quedan en `docs/04 Cierre/img/`.

## Línea base de 115 SP al cierre

| Resultado | Elementos | SP |
|---|---|---:|
| Finalizados | US-001 a US-006, US-008, US-009, US-010 y US-012; EN-001 a EN-008 | 104 |
| Fuera del MVP desde el 25/11/2026, con etiqueta y comentario en Jira | [US-007 / ECL-13](https://continental-team-il84x39k.atlassian.net/browse/ECL-13) (reoptimización) y [US-011 / ECL-17](https://continental-team-il84x39k.atlassian.net/browse/ECL-17) (compensación de carbono) | 11 |

También quedan en el backlog, fuera de la línea base: staging ([ECL-107](https://continental-team-il84x39k.atlassian.net/browse/ECL-107)), cola con worker para RNF-002 ([ECL-121](https://continental-team-il84x39k.atlassian.net/browse/ECL-121)) y alerta de errores 5xx ([ECL-122](https://continental-team-il84x39k.atlassian.net/browse/ECL-122)). El EVM del proyecto usa esta línea base: [03 Reporte EVM](<../04 Cierre/03 Reporte de Análisis de Valor Ganado - EVM V_1_0_0.md>).

## Trabajo agregado fuera de la línea base

| Origen | Elementos Jira |
|---|---|
| Calidad y seguridad (Sprint 3) | ECL-65 a ECL-77 |
| Green IT (Inspección 4) | ECL-108 a ECL-118 |
| Inspección 5: E2E, despliegue, SUS y documentos | ECL-124 a ECL-127 |
| Evaluación final y hallazgos de la Revisión del Sprint 4 | ECL-128 a ECL-141 |

## Historial de versiones

| Versión | Fecha | Cambio |
|---|---|---|
| 1.0.0 | 11/09/2026 | Línea base y evidencias iniciales conservadas en el documento original. |
| 1.0.1 | 02/10/2026 | Adenda: reprogramación confirmada, estado Jira, merges y validación independiente; aceptación pendiente. |
| 1.1.0 | 02/12/2026 | Cierre: sprints 1 a 5 con fechas, cierre y SP; resultado de la línea base de 115 SP; trabajo agregado. Autor: Antony Munive Ríos (ECL-136). |

[← Volver al README principal](../../README.md)
