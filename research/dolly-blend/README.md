# Dolly · Combinación de tres políticas

**Decisión experimental.** Conservar las referencias. La mezcla no superó el [criterio previo](PROTOCOL.md). En HoldemBot quedó 7,19 BB/100 por debajo de ACPC, con un intervalo que incluye cero, y 23,88 por debajo de la revisada, con un IC del 95 % de −39,48 a −8,28. El promedio entre entornos favorece a la mezcla frente a ACPC y la revisada, pero la diferencia frente a la inicial fue de −1,08 BB/100 y admite ambos signos. No se cambió el despliegue ni se inició una campaña de Slumbot.

## Comparación en BB/100

| Rival | Manos por política | ACPC | Inicial | Revisada | Mezcla |
|---|---:|---:|---:|---:|---:|
| HoldemBot | 10000 | −33,65 | −40,05 | −16,96 | −40,84 |
| Dolly Final | 10000 | 10,48 | 61,34 | 16,01 | 61,12 |
| Estable | 5000 | 126,84 | 239,53 | 135,98 | 237,43 |
| Cambiante | 5000 | 62,45 | 164,14 | 78,77 | 162,90 |
| Reservado | 5000 | 97,56 | 183,68 | 118,97 | 182,61 |

Los cuatro resultados de cada fila corresponden a los mismos mazos y posiciones. Se usaron 50 bloques independientes de 100 mazos por rival en ambos asientos para HoldemBot y Final. En cada entorno sintético se usaron 20 sesiones de 250 manos. El historial de cada participante evoluciona con sus decisiones. Las 140.000 observaciones representan 35.000 situaciones emparejadas y 25.000 mazos de examen. Las tasas de experimentos anteriores emplean otras semillas.

## Diferencias emparejadas en BB/100

| Rival | Mezcla menos ACPC | Mezcla menos inicial | Mezcla menos revisada |
|---|---:|---:|---:|
| HoldemBot | −7,19 [−25,81 a 11,42] | −0,79 [−14,24 a 12,65] | −23,88 [−39,48 a −8,28] |
| Dolly Final | 50,64 [26,17 a 75,10] | −0,22 [−1,36 a 0,92] | 45,11 [23,78 a 66,44] |
| Estable | 110,59 [62,92 a 158,26] | −2,10 [−11,79 a 7,59] | 101,45 [55,78 a 147,12] |
| Cambiante | 100,45 [47,86 a 153,04] | −1,24 [−4,76 a 2,28] | 84,13 [44,70 a 123,56] |
| Reservado | 85,05 [28,70 a 141,40] | −1,07 [−12,58 a 10,44] | 63,64 [12,02 a 115,26] |
| Media ponderada | 67,91 [45,38 a 90,43] | −1,08 [−5,96 a 3,79] | 54,09 [34,38 a 73,80] |

Los intervalos por rival son de Student al 95 % sobre las diferencias por bloque. El promedio da 20 % de peso a cada entorno y emplea grados de libertad de Welch e intervalos bilaterales del 98,333 % por Bonferroni. Los análisis por posición y por tipo de decisión son exploratorios. Las cinco configuraciones no representan una población humana.

## Qué aportó cada propuesta

La [base ACPC](../../scripts/dolly_acpc.py) muestrea una acción. Las [correcciones inicial y revisada](../../scripts/dolly_policy.py) la valoran sobre el mismo estado. El [selector](../../scripts/dolly_blend.py) ordena las alternativas distintas según la ventaja que estima frente a conservar ACPC. Si todas las ventajas son nulas o negativas mantiene la propuesta base. Usa contexto público, posición, fuerza estimada de la mano, historial observable y estimaciones de las correcciones. No recibe el identificador del rival, sus cartas, la semilla ni información futura.

Se usaron 96.000 manos nuevas en 384 sesiones de entrenamiento con cuatro entornos igualmente representados. La etiqueta es la diferencia de retorno terminal de cada alternativa respecto a ACPC, dividida por el bote tras igualar. Los retiros se valoraron por lo ya aportado. Hubo 26.891 manos con alguna alternativa sugerida. Solo en 30 hubo dos cambios distintos entre sí. De las 26.921 propuestas de cambio deduplicadas, 24.358 provinieron solo de la inicial, 387 solo de la revisada y 2.176 de ambas. El entrenamiento quedó dominado por la primera corrección.

| Rival | Sin decisión de flop | Unanimidad ACPC | Conservó ACPC ante alternativa | Solo inicial | Solo revisada | Ambas correcciones |
|---|---:|---:|---:|---:|---:|---:|
| HoldemBot | 3789 | 4326 | 656 | 1003 | 71 | 155 |
| Dolly Final | 640 | 4673 | 33 | 4421 | 6 | 227 |
| Estable | 934 | 2545 | 53 | 1375 | 7 | 86 |
| Cambiante | 687 | 2586 | 32 | 1609 | 2 | 84 |
| Reservado | 1115 | 2566 | 58 | 1145 | 9 | 107 |

Contra HoldemBot, los 1.003 cambios aceptados que propuso solo la inicial sumaron −2.007,33 BB de diferencia respecto de ACPC. Los 71 de la revisada aportaron +359 BB y los 155 compartidos +929 BB. La suma fue −719,33 BB. Es un desglose posterior al examen. No permite asegurar que rechazar todo cambio exclusivo de la inicial vaya a mejorar otra muestra. La hipótesis para el próximo ensayo es calibrar por separado el valor de aceptar o rechazar una propuesta cuando las otras dos versiones coinciden, con datos nuevos y sin identificar al rival por nombre.

## Desglose

| Rival y política | BB/100 [IC 95 %] | Neto BB | Bruto ganado | Bruto perdido | Pérdidas ≥30 BB | Stacks perdidos | Cambios / decisiones | Ciega grande | Botón |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HoldemBot · ACPC | −33,65 [−60,54 a −6,76] | −3365,00 | 28086,00 | 31451,00 | 170 | 24 | 0 / 27435 | −54,74 | −12,56 |
| HoldemBot · Inicial | −40,05 [−69,64 a −10,46] | −4005,00 | 30417,00 | 34422,00 | 194 | 34 | 1792 / 26567 | −54,78 | −25,32 |
| HoldemBot · Revisada | −16,96 [−44,03 a 10,11] | −1696,00 | 29072,00 | 30768,00 | 168 | 22 | 354 / 27212 | −35,48 | 1,56 |
| HoldemBot · Mezcla | −40,84 [−70,17 a −11,52] | −4084,33 | 29904,00 | 33988,33 | 189 | 32 | 1229 / 26594 | −67,66 | −14,03 |
| Dolly Final · ACPC | 10,48 [−15,39 a 36,36] | 1048,50 | 31048,67 | 30000,17 | 138 | 21 | 0 / 36821 | −12,12 | 33,09 |
| Dolly Final · Inicial | 61,34 [25,37 a 97,31] | 6134,16 | 41754,32 | 35620,16 | 182 | 36 | 4682 / 35275 | 64,25 | 58,44 |
| Dolly Final · Revisada | 16,01 [−12,43 a 44,45] | 1601,00 | 32482,17 | 30881,17 | 141 | 26 | 223 / 36692 | −3,15 | 35,17 |
| Dolly Final · Mezcla | 61,12 [25,41 a 96,83] | 6112,16 | 41706,32 | 35594,16 | 182 | 36 | 4654 / 35288 | 63,57 | 58,68 |
| Estable · ACPC | 126,84 [39,31 a 214,37] | 6342,00 | 24550,50 | 18208,50 | 83 | 13 | 0 / 16669 | 153,22 | 100,46 |
| Estable · Inicial | 239,53 [145,14 a 333,92] | 11976,50 | 30627,50 | 18651,00 | 86 | 16 | 1513 / 16458 | 242,28 | 236,78 |
| Estable · Revisada | 135,98 [47,07 a 224,89] | 6799,00 | 25181,50 | 18382,50 | 87 | 13 | 97 / 16614 | 158,06 | 113,90 |
| Estable · Mezcla | 237,43 [138,20 a 336,66] | 11871,50 | 30327,50 | 18456,00 | 82 | 16 | 1468 / 16490 | 225,84 | 249,02 |
| Cambiante · ACPC | 62,45 [16,64 a 108,26] | 3122,50 | 20373,00 | 17250,50 | 87 | 6 | 0 / 17299 | 59,80 | 65,10 |
| Cambiante · Inicial | 164,14 [110,51 a 217,77] | 8207,00 | 25579,00 | 17372,00 | 85 | 7 | 1725 / 16947 | 177,10 | 151,18 |
| Cambiante · Revisada | 78,77 [31,17 a 126,37] | 3938,50 | 21319,00 | 17380,50 | 87 | 6 | 89 / 17256 | 92,68 | 64,86 |
| Cambiante · Mezcla | 162,90 [107,97 a 217,83] | 8145,00 | 25451,00 | 17306,00 | 83 | 7 | 1695 / 16961 | 175,82 | 149,98 |
| Reservado · ACPC | 97,56 [16,81 a 178,31] | 4878,00 | 21652,00 | 16774,00 | 82 | 10 | 0 / 16392 | 87,10 | 108,02 |
| Reservado · Inicial | 183,68 [108,23 a 259,13] | 9184,00 | 27816,00 | 18632,00 | 97 | 17 | 1312 / 16071 | 173,62 | 193,74 |
| Reservado · Revisada | 118,97 [38,45 a 199,49] | 5948,50 | 23156,00 | 17207,50 | 84 | 11 | 127 / 16308 | 111,46 | 126,48 |
| Reservado · Mezcla | 182,61 [105,55 a 259,67] | 9130,50 | 27645,00 | 18514,50 | 94 | 17 | 1261 / 16110 | 169,86 | 195,36 |

Las pérdidas brutas se expresan como magnitudes positivas. Las dos columnas de posición son BB/100. El cambio de política se limita a la primera decisión del flop en mesas de dos asientos con 200 BB por lado. Se hicieron 1.152 casos de regresión de 2 a 10 asientos. En 1.074 se comprobó equivalencia fuera del ámbito de la corrección. No se midió una mejora de fuerza en mesas de 3 a 10 ni en torneos con eliminación.

## Reproducción

[Datos de entrenamiento](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53182864295) · [Ajuste](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53183029226) · [Examen](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53183158042) · [Auditoría de los 57 ZIP](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53183621275)

[Pesos](gate.json) · [Entrenamiento](fit.json) · [Manifiesto de ejecuciones y huellas](sources.json) · [Resumen](summary.json) · [Bloques](blocks.csv) · [Desglose de decisiones](blend.json)

Archivos por reparto de [HoldemBot](paired-holdem.csv), [Final](paired-final.csv), [estable](paired-stable.csv), [cambiante](paired-changing.csv) y [reservado](paired-unseen.csv). El saldo centibb está en centésimas de BB. El asiento 1 es el botón. En initial, revision y chosen, −1 conserva la base, 0 retira, 1 pasa o iguala y 2 apuesta o sube al importe definido en el menú. El campo source indica si no hubo decisión.

El [verificador](../../scripts/blend_verify.py) recalcula la estadística desde los CSV con `python scripts/blend_verify.py` en Actions con Python 3.11 y SciPy 1.17.1. El modo `--archives` requiere acceso de lectura a Actions mientras estén disponibles los ZIP originales. Para repetir la simulación en otra rama experimental, adaptar los filtros de rama e identificadores de origen de los flujos de [generación](../../.github/workflows/dolly-blend-data.yml), [ajuste](../../.github/workflows/dolly-blend-fit.yml) y [examen](../../.github/workflows/dolly-blend-exam.yml), en ese orden. Comparar las huellas de los pesos. La [verificación](../../.github/workflows/dolly-blend-audit.yml) requiere los datos y el manifiesto de las ejecuciones correspondientes.
