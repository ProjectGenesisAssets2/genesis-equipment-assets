# Dolly · Mezcla calibrada por aperturas públicas

**Resultado.** Se cumplieron los dos criterios específicos fijados antes del examen. La política calibrada mejora frente a la mezcla anterior contra HoldemBot y conserva el rendimiento frente a Dolly Final dentro del margen establecido. La hipótesis de superioridad integral frente a las cuatro referencias queda sin demostrar. La candidata sigue en investigación. No se modificó el despliegue ni se inició Slumbot.

## Rendimiento en BB/100

| Rival | Manos por política | ACPC | Inicial | Revisada | Mezcla | Calibrada |
|---|---:|---:|---:|---:|---:|---:|
| HoldemBot | 30000 | 3,64 | −6,04 | 8,18 | −4,25 | 8,62 |
| Dolly Final | 10000 | 23,66 | 44,70 | 29,81 | 43,51 | 43,36 |
| Estable | 5000 | 94,17 | 218,33 | 119,45 | 216,93 | 218,45 |
| Cambiante | 5000 | 42,55 | 153,96 | 55,77 | 149,79 | 154,68 |
| Reservado | 5000 | −12,91 | 30,22 | −6,72 | 24,16 | 31,55 |

Contra HoldemBot la diferencia emparejada fue de +12,88 BB/100. La versión anterior perdió 1.276,49 BB y la calibrada ganó 2.586,86 BB, una diferencia de 3.863,35 BB. El IC del 95 % de la diferencia va de +4,29 a +21,47. El IC de la tasa absoluta de la calibrada abarca de −7,98 a +25,23. El resultado respalda la mejora relativa. Sigue abierta la cuestión de si Dolly tiene una ventaja sostenida contra ese oponente. La diferencia con la revisada fue de solo +0,44 BB/100 y su intervalo incluye cero.

Contra Final la diferencia respecto de la mezcla fue de −0,15 BB/100 con IC de −1,56 a +1,26. La calibrada quedó 1,34 BB/100 por debajo de la inicial, con IC nominal de −2,33 a −0,34. Los tres saldos sintéticos medios subieron frente a la mezcla, con intervalos de diferencia que contienen cero.

## Diferencias emparejadas en BB/100

Se resta cada referencia a la versión calibrada. Los intervalos por rival son del 95 %. La media usa el 98,75 % por contraste.

| Rival | Frente a mezcla | Frente a ACPC | Frente a inicial | Frente a revisada |
|---|---:|---:|---:|---:|
| HoldemBot | 12,88 [4,29 a 21,47] | 4,98 [−2,67 a 12,64] | 14,67 [4,49 a 24,84] | 0,44 [−2,85 a 3,74] |
| Dolly Final | −0,15 [−1,56 a 1,26] | 19,70 [−1,26 a 40,67] | −1,34 [−2,33 a −0,34] | 13,55 [−6,50 a 33,60] |
| Estable | 1,52 [−5,00 a 8,04] | 124,28 [61,81 a 186,75] | 0,12 [−0,09 a 0,33] | 99,00 [41,11 a 156,89] |
| Cambiante | 4,89 [−5,70 a 15,48] | 112,13 [42,64 a 181,62] | 0,72 [−0,90 a 2,34] | 98,91 [36,61 a 161,21] |
| Reservado | 7,39 [−4,56 a 19,34] | 44,46 [0,91 a 88,01] | 1,33 [−7,10 a 9,76] | 38,27 [−4,61 a 81,15] |
| Media ponderada | 5,31 [0,53 a 10,08] | 61,11 [35,05 a 87,18] | 3,10 [−0,26 a 6,46] | 50,03 [26,00 a 74,07] |

La diferencia media de +5,31 BB/100 frente a la mezcla tiene intervalo de +0,53 a +10,08. Frente a la inicial, el intervalo de −0,26 a +6,46 incluye cero. No se declara superioridad general. Las tasas de otros exámenes usaron repartos distintos y no entran en los contrastes.

## Qué cambió en las apuestas

| Rival | Peso medio de la revisada | Sin decisión de flop | Unanimidad ACPC | Conservó ACPC ante alternativa | Solo inicial | Solo revisada | Ambas correcciones |
|---|---:|---:|---:|---:|---:|---:|---:|
| HoldemBot | 88,17 % | 11375 | 12897 | 4356 | 344 | 288 | 740 |
| Dolly Final | 0,99 % | 638 | 4712 | 39 | 4364 | 1 | 246 |
| Estable | 0,44 % | 853 | 2555 | 14 | 1474 | 0 | 104 |
| Cambiante | 0,63 % | 741 | 2603 | 12 | 1546 | 0 | 98 |
| Reservado | 0,87 % | 1156 | 2481 | 25 | 1227 | 0 | 111 |

Contra HoldemBot la nueva política cambió 1.372 decisiones de ACPC frente a 3.744 de la mezcla anterior. En las manos en las que conservó ACPC ante una alternativa, la diferencia agregada frente a la mezcla fue de +2.939,35 BB. Es una partición descriptiva posterior al examen y no identifica el efecto causal de una decisión. Las pérdidas grandes bajaron de 533 a 446 y los stacks perdidos de 67 a 63. La revisada todavía perdió menos stacks (60). En Final se mantuvieron 25 stacks perdidos y se registró una pérdida grande adicional.

## Saldos y riesgo por configuración

| Rival y política | BB/100 [IC 95 %] | Neto BB | Bruto ganado | Bruto perdido | Pérdidas ≥30 BB | Stacks perdidos | Cambios / decisiones | Ciega grande | Botón |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HoldemBot · ACPC | 3,64 [−11,30 a 18,58] | 1091,52 | 88659,85 | 87568,33 | 420 | 58 | 0 / 82053 | 13,27 | −5,99 |
| HoldemBot · Inicial | −6,04 [−24,69 a 12,61] | −1812,99 | 94315,84 | 96128,83 | 544 | 74 | 5490 / 79658 | 4,62 | −16,71 |
| HoldemBot · Revisada | 8,18 [−7,60 a 23,96] | 2453,86 | 90622,19 | 88168,33 | 442 | 60 | 1057 / 81354 | 17,37 | −1,01 |
| HoldemBot · Mezcla | −4,25 [−22,44 a 13,93] | −1276,49 | 93722,84 | 94999,33 | 533 | 67 | 3744 / 79654 | −0,30 | −8,21 |
| HoldemBot · Calibrada | 8,62 [−7,98 a 25,23] | 2586,86 | 91296,19 | 88709,33 | 446 | 63 | 1372 / 81206 | 15,12 | 2,12 |
| Dolly Final · ACPC | 23,66 [−0,04 a 47,35] | 2365,51 | 29336,84 | 26971,33 | 115 | 11 | 0 / 36696 | 3,24 | 44,07 |
| Dolly Final · Inicial | 44,70 [15,68 a 73,72] | 4469,67 | 36997,67 | 32528,00 | 167 | 25 | 4645 / 35223 | 35,72 | 53,67 |
| Dolly Final · Revisada | 29,81 [5,74 a 53,87] | 2980,84 | 30444,17 | 27463,33 | 122 | 12 | 241 / 36560 | 15,00 | 44,61 |
| Dolly Final · Mezcla | 43,51 [14,39 a 72,62] | 4350,67 | 36863,67 | 32513,00 | 166 | 25 | 4615 / 35231 | 34,46 | 52,55 |
| Dolly Final · Calibrada | 43,36 [14,19 a 72,53] | 4336,00 | 36928,00 | 32592,00 | 167 | 25 | 4611 / 35218 | 34,13 | 52,59 |
| Estable · ACPC | 94,17 [−15,54 a 203,88] | 4708,50 | 25069,50 | 20361,00 | 99 | 20 | 0 / 16833 | 83,38 | 104,96 |
| Estable · Inicial | 218,33 [75,28 a 361,38] | 10916,50 | 32356,50 | 21440,00 | 119 | 22 | 1581 / 16576 | 180,42 | 256,24 |
| Estable · Revisada | 119,45 [4,95 a 233,95] | 5972,50 | 26385,50 | 20413,00 | 97 | 21 | 110 / 16767 | 111,14 | 127,76 |
| Estable · Mezcla | 216,93 [74,66 a 359,20] | 10846,50 | 32187,50 | 21341,00 | 116 | 22 | 1554 / 16585 | 178,90 | 254,96 |
| Estable · Calibrada | 218,45 [75,42 a 361,48] | 10922,50 | 32360,50 | 21438,00 | 119 | 22 | 1578 / 16573 | 180,74 | 256,16 |
| Cambiante · ACPC | 42,55 [−11,17 a 96,27] | 2127,50 | 20739,50 | 18612,00 | 101 | 12 | 0 / 17216 | 50,90 | 34,20 |
| Cambiante · Inicial | 153,96 [72,70 a 235,22] | 7698,00 | 26713,50 | 19015,50 | 99 | 15 | 1652 / 16819 | 123,96 | 183,96 |
| Cambiante · Revisada | 55,77 [4,28 a 107,26] | 2788,50 | 21568,50 | 18780,00 | 102 | 12 | 98 / 17148 | 64,94 | 46,60 |
| Cambiante · Mezcla | 149,79 [64,95 a 234,63] | 7489,50 | 26497,00 | 19007,50 | 99 | 15 | 1629 / 16835 | 123,70 | 175,88 |
| Cambiante · Calibrada | 154,68 [73,91 a 235,45] | 7734,00 | 26723,50 | 18989,50 | 98 | 15 | 1644 / 16820 | 123,96 | 185,40 |
| Reservado · ACPC | −12,91 [−67,54 a 41,72] | −645,50 | 18380,00 | 19025,50 | 105 | 15 | 0 / 16228 | 6,24 | −32,06 |
| Reservado · Inicial | 30,22 [−29,12 a 89,56] | 1511,00 | 22242,50 | 20731,50 | 123 | 23 | 1355 / 15796 | 70,34 | −9,90 |
| Reservado · Revisada | −6,72 [−65,45 a 52,01] | −336,00 | 19622,50 | 19958,50 | 111 | 19 | 117 / 16150 | 29,42 | −42,86 |
| Reservado · Mezcla | 24,16 [−37,76 a 86,08] | 1208,00 | 21862,50 | 20654,50 | 122 | 23 | 1286 / 15845 | 64,78 | −16,46 |
| Reservado · Calibrada | 31,55 [−27,13 a 90,23] | 1577,50 | 22179,50 | 20602,00 | 122 | 22 | 1338 / 15803 | 67,38 | −4,28 |

Las pérdidas brutas figuran como magnitudes positivas. Las tasas por asiento son BB/100. Un stack equivale a 200 BB. Se contabilizan como cambios también las modificaciones de tamaño de subida. Hubo 1.152 regresiones en 2 a 10 asientos, con equivalencia en 1.074 casos fuera de la ruta experimental. No se midió una mejora de fuerza de 3 a 10 jugadores ni en torneos con eliminación.

## Por qué cambiar el selector

En el [estudio anterior](../dolly-blend/README.md), 24.358 de 26.921 alternativas de entrenamiento provenían solo de la inicial. La mezcla acabó imitando gran parte de su juego. El nuevo selector aprende de las oportunidades que tiene el rival de abrir desde el botón. Hay una observación por oportunidad, independientemente de si Dolly contempla cambiar una decisión posterior. La distribución de propuestas deja de determinar la muestra usada para calibrar el selector.

## Cómo se decide

1. La [política ACPC](../../scripts/dolly_acpc.py) propone una jugada. Las versiones inicial y revisada calculan su propia valoración de las alternativas legales respecto a esa misma jugada.
2. El [modelo de aperturas](../../scripts/calibration.py) cuenta cuántas de las últimas 48 oportunidades del rival en el botón terminaron en una subida inicial. No incluye la mano en curso. Al cambiar de asiento sigue al mismo rival. Al cambiar de rival limpia el historial. Cada sesión empieza sin observaciones.
3. Se compara la verosimilitud de la cuenta bajo las dos distribuciones de calibración. Cada una parte de una distribución beta con ambos parámetros iguales a 0,5 y recibe sus respectivos conteos de entrenamiento. Se asigna igual probabilidad previa a las dos distribuciones. El peso de la revisión es la probabilidad posterior del grupo de autojuego bajo ese modelo. Es una medida de similitud de apertura dentro de ese modelo. No mide el nivel de habilidad. La independencia de las observaciones es aproximada en rivales cambiantes.
4. El [selector](../../scripts/dolly_policy.py) calcula para cada alternativa recomendada la suma de la ventaja inicial multiplicada por uno menos el peso y la ventaja revisada multiplicada por el peso. Conserva ACPC si ninguna supera cero. Usa importes legales completos. La propuesta de la base puede ser un all-in. No se añaden perfiles ni identificadores como entradas predictivas.

El peso se fija al iniciar la mano. La corrección solo actúa en la primera decisión del flop con dos jugadores y stacks iniciales de 200 BB. El resto del juego usa la arquitectura anterior. El comportamiento fuera de esa condición se compara contra la referencia.

## Ajuste y validación de la señal

Se observaron 1.041 subidas en 6.000 aperturas de rivales sintéticos y 1.810 en 2.000 aperturas de autojuego (17,35 % y 90,50 %). El [ajuste](fit.json) y las [120 sesiones](calibration.csv) están versionados. En las 4.000 oportunidades reservadas la puntuación de Brier con igual peso de los dos grupos fue de 0,02178 frente a 0,25 de asignar siempre 50 %. Se evalúa la distinción entre esos grupos de entrenamiento. Un rival agresivo puede ser débil y uno pasivo puede ser fuerte. La habilidad de la política se contrasta aparte con fichas virtuales.

## Diseño del examen

[Protocolo previo](PROTOCOL.md). Los parámetros de las cinco versiones quedaron congelados para el examen. Las decisiones se limitan a cartas propias, información pública e historia anterior. Se comparan las mismas semillas y posiciones, manteniendo el historial de cada política. Se usaron 150 bloques de 100 mazos en ambas posiciones contra HoldemBot y 50 contra Final. Cada uno de los tres entornos sintéticos usa 20 sesiones de 250 manos. En total son 35.000 mazos distintos y 55.000 situaciones por política. Los dos asientos del mismo mazo permanecen en un único bloque al calcular la incertidumbre.

Se comprueba la separación de las semillas previas, se regeneran las huellas de los mazos a partir de cada semilla y se descarta cualquier coincidencia de mazos entre la calibración y el examen. Los intervalos por rival usan t de Student sobre los bloques emparejados. La media de cinco entornos con igual peso usa las varianzas por bloque, grados de libertad de Welch e intervalos del 98,75 % por Bonferroni para cuatro contrastes. Este promedio no estima el rendimiento en una población de personas.

La prueba principal exige que el límite inferior del IC del 95 % frente a la mezcla previa sea positivo contra HoldemBot. El criterio de conservación frente a Final requiere que ese límite sea mayor que −10 BB/100. El margen se fijó antes del examen como tolerancia de diseño. Para declarar superioridad integral deben cumplirse ambos requisitos y los cuatro límites inferiores del promedio deben ser positivos.

## GitHub Actions

| Etapa | Commit | Ejecución | Trabajos | Máximo por trabajo |
|---|---|---|---:|---:|
| Ajuste y validación | [13c455098](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/13c455098209c29c3abbbb1b2ca219d1068ff9d0) | [53195797168](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53195797168) | 1 | 74 s |
| Examen y regresiones | [49f639864](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/49f639864afe4427f5d675b5b960679b0dbcb1db) | [53195976640](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53195976640) | 40 | 186 s |
| Auditoría independiente | [321f11773](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/321f11773091f7d589761c68e11fa92d62a37de5) | [53196593246](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53196593246) | 1 | 33 s |

## Evidencia y reproducción

* [Ajuste de la señal](../../scripts/calibration_fit.py), [asignación de semillas](../../scripts/policy_trial.py), [cruces con modelos congelados](../../scripts/policy_other.py), [entornos sintéticos](../../scripts/policy_synthetic.py) y [regresiones](../../scripts/policy_regression.py).
* [Resumen de resultados](summary.json), [análisis por posición y tipo de propuesta](comparison.json), [bloques](blocks.csv) y [manifiesto de ejecuciones con huellas SHA-256](sources.json).
* Resultados por mano para [HoldemBot](paired-holdem.csv), [Final](paired-final.csv), [estable](paired-stable.csv), [cambiante](paired-changing.csv) y [generador reservado](paired-unseen.csv). Las columnas centibb se expresan en centésimas de BB. El asiento 1 es el botón. En initial, revision y chosen, −1 conserva la propuesta de ACPC, 0 retira, 1 pasa o iguala y 2 apuesta o sube. Las columnas trials y raises recogen oportunidades de apertura y subidas observadas anteriormente. La columna weight contiene el peso de la revisión antes de la mano.
* Para repetir la estadística con los archivos versionados, ejecutar en Actions `python scripts/calibration_verify.py` con Python 3.11 y SciPy 1.17.1. El modo `--archives` requiere acceso de lectura a los artefactos originales antes de su caducidad. Se comparan las decisiones anteriores a la mano contra la secuencia pública de apertura extraída de los registros de HoldemBot y Final.
* Para repetir la simulación hay que adaptar el filtro de rama en una copia independiente de los flujos de [ajuste](../../.github/workflows/dolly-calibration-fit.yml) y [examen](../../.github/workflows/dolly-calibration-exam.yml). Sustituir el identificador de origen por el del nuevo ajuste. Los pesos y los conteos deben coincidir antes de evaluar. El flujo de [verificación](../../.github/workflows/dolly-calibration-audit.yml) usa los ZIP identificados en el manifiesto. Mantener juntos el manifiesto y los CSV de la misma ejecución.
