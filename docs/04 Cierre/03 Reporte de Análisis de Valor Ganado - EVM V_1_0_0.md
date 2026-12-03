[⬅️ Volver al README Principal](../../README.md)

# Reporte de Análisis de Valor Ganado - EVM (Earned Value Analysis Report)

- **Proyecto:** EcoLogística Lima: Optimizador de Rutas Sostenibles para DistriRápido S.A.C. | **Presupuesto hasta la Conclusión (BAC):** USD 114 000,00 (subtotal del [presupuesto](<../02 Planificación/04 Presupuesto del proyecto V_1_0_0.md>); la contingencia de USD 13 680,00 va aparte y no entra en PV, EV ni AC) | **Estado General:** 🟢 Verde al corte del 02/12/2026: SPI 1,06 y CPI 5,99; ganados 104 de los 115 SP de la línea base (90,43 %) | **Versión:** 1.0.0

## 1. Métricas de Desempeño EVM

| Métrica / Indicador | Periodo Actual | Acumulado Periodo Actual | Acumulado Periodo Anterior |
|---|---|---|---|
| **Valor Planificado (PV)** | USD 12 550,46 (21/11 al 02/12/2026, sprint de cierre) | USD 97 266,06 (al 02/12/2026) | USD 84 715,60 (al 20/11/2026, fin del Sprint 4) |
| **Valor Ganado (EV)** | USD 4 956,52 (5 SP: US-010, [ECL-16](https://continental-team-il84x39k.atlassian.net/browse/ECL-16)) | USD 103 095,65 (104 de 115 SP) | USD 98 139,13 (99 de 115 SP) |
| **Costo Real (AC)** | USD 2 710,00 (74 h) | USD 17 200,00 (474 h) | USD 14 490,00 (400 h) |
| **Variación del Cronograma (SV = EV - PV)** | USD -7 593,94 | USD 5 829,60 | USD 13 423,53 |
| **Variación del Costo (CV = EV - AC)** | USD 2 246,52 | USD 85 895,65 | USD 83 649,13 |
| **Índice de Desempeño del Cronograma (SPI = EV / PV)** | 0,39 | 1,06 | 1,16 |
| **Índice de Desempeño del Costo (CPI = EV / AC)** | 1,83 | 5,99 | 6,77 |

## 2. Porcentajes de Avance Acumulado (Respecto al BAC)

- **Porcentaje Planificado (PV / BAC):** 85,32%
- **Porcentaje Ganado (EV / BAC):** 90,43%
- **Porcentaje Gastado (AC / BAC):** 15,09%

## 3. Análisis de Desviaciones

- **Causa raíz de la variación del cronograma:** El PV reparte el BAC en forma lineal entre el inicio (31/08/2026) y el cierre académico (18/12/2026) del [Acta de constitución](<../01 Inicio/02. Acta de constitución V_1_1_0.md>) (hitos H1 a H6), porque el Acta no asigna montos por hito. El EV cuenta solo los 115 SP de la línea base del backlog del 11/09/2026 ([02 Artefactos Jira](<../02 Planificación/02 Artefactos Jira V_1_0_0.md>)), finalizados en Jira por sprint: 28, 27, 5, 39 y 5 SP. En los Sprints 1 a 3 el SPI estuvo por debajo de 1 (0,70, 0,95 y 0,89; ver [evm-por-sprint.csv](<datos/evm-por-sprint.csv>)): el Sprint 3 se dedicó a calidad y seguridad (tareas ECL-65 a ECL-77, fuera de la línea base) y solo cerró US-012. El Sprint 4 recuperó el atraso al cerrar US-006 (13 SP), US-008, US-009, EN-003 y EN-008, y llevó el SPI a 1,16. En el periodo actual el SPI es 0,39 porque el trabajo del cierre (documentos, video, botón «Optimizar fecha» y aviso de versión nueva) no está en la línea base. Solo US-010 ganó valor. US-007 (8 SP) y US-011 (3 SP) se sacaron del alcance del MVP el 25/11.
- **Impacto en el cronograma:** El acumulado sigue adelantado (SV de USD 5 829,60; SPI 1,06). El MVP quedó en producción el 20/11/2026 y la evaluación final es el 04/12/2026, antes del 18/12/2026 que fijaba H6. Los 11 SP sin ganar (9,57 % del BAC) no se van a ejecutar en este proyecto: quedan en el backlog como trabajo futuro y no afectan la fecha de cierre.
- **Causa raíz de la variación del costo:** El AC son las horas reales de cada integrante en el [formulario de cierre](<datos/horas-y-animo.csv>) (5 de 5 respuestas, autodeclaradas entre el 25 y el 26/11/2026) por la tarifa de su rol en el presupuesto: Julio USD 40 (Project Manager), Antony USD 50 (Senior Backend / Optimization), José USD 35 (Frontend), Giancarlo USD 30 (UI/UX) y Frank USD 30 (QA, por la definición y ratificación de criterios BDD). Licencias e infraestructura costaron USD 0: Jira, GitHub, SonarCloud y Render se usaron en planes gratuitos. Las 474 h declaradas equivalen al 16,2 % de las 2 920 h que estimaba el presupuesto. Hay dos causas. El presupuesto valoriza un equipo profesional a tiempo completo, mientras que el equipo académico dedicó horas parciales. Además, el desarrollo se apoyó en asistentes de IA, contratos con datos simulados y CI automatizado. El CPI de 5,99 refleja esa diferencia de valorización más que un ahorro operativo real. Que las horas sean autodeclaradas y no salgan de un registro diario es una limitación de la medición. Todas las cifras se recalculan con `python scripts/evm_cierre.py`, que escribe [evm-por-sprint.csv](<datos/evm-por-sprint.csv>) con PV, EV, AC, SV, CV, SPI, CPI y CSI por sprint.
- **Impacto en el presupuesto:** El costo real acumulado (USD 17 200,00) usa el 15,09 % del BAC. La reserva de contingencia (USD 13 680,00) no se usó: ninguno de los riesgos materializados pidió gasto (la exposición de una credencial de la base se atiende rotándola en Render, sin costo, y el plan gratuito cubrió el despliegue). La variación del costo supera el ±10 % del objetivo SMART de costo del Acta, pero hacia abajo, y se mantiene dentro del techo de USD 135 000.

## 4. Estimaciones a la Conclusión (EAC)

- **Fórmula 1 (EAC = BAC / CPI):** USD 114 000,00 / 5,99 = USD 19 019,23 (ETC USD 1 819,23; VAC USD 94 980,77)
- **Fórmula 2 (EAC = BAC / (CPI × SPI)):** USD 114 000,00 / (5,99 × 1,06) = USD 17 943,78 (ETC USD 743,78; VAC USD 96 056,22)
- **Fórmula 3 (EAC = AC + [(BAC - EV) / (CPI × SPI)]):** USD 17 200,00 + USD 10 904,35 / (5,99 × 1,06) = USD 18 916,36 (ETC USD 1 716,36; VAC USD 95 083,64)
- **EAC Seleccionado, Justificación y Explicación:** **Fórmula 3, USD 18 916,36.** Parte del costo real ya gastado y estima solo el trabajo pendiente de la línea base (USD 10 904,35, los 11 SP de US-007 y US-011) con el desempeño combinado de costo y cronograma del proyecto. La fórmula 1 recalcula todo el BAC con el CPI, incluido el trabajo ya hecho. La fórmula 2 además castiga el cronograma completo, aunque el proyecto termina antes de la fecha del Acta. Como US-007 y US-011 salieron del MVP, el costo de cierre al 04/12/2026 se acerca más al AC (USD 17 200,00 más las horas de los dos últimos días). El EAC elegido es el techo si ese trabajo se retoma con el mismo equipo y el mismo desempeño.
