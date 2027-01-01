# Dolly Calibrada · Ensayo confirmatorio

**Se replicó la mejora frente a la mezcla anterior contra HoldemBot y se cumplió el margen de conservación frente a Final.** No se estableció superioridad global sobre las cuatro versiones. Las tasas absolutas frente a HoldemBot siguen siendo inciertas.

| Criterio previo | Resultado de la réplica | Dictamen |
|---|---|---|
| Ventaja frente a la mezcla contra HoldemBot, límite inferior mayor que cero | +10,47 BB/100, IC 95 % de +3,95 a +16,99 | Cumplido |
| Conservar rendimiento frente a Final, límite inferior mayor que −10 | −0,68 BB/100, IC 95 % de −4,69 a +3,34 | Cumplido |
| Superar en la media del panel a cada referencia con corrección por cuatro contrastes | Contra la mezcla, +1,18 BB/100, IC 98,75 % de −5,25 a +7,61 | Sin demostrar |

En las 60.000 manos por versión contra HoldemBot, la mezcla perdió 3.687,17 BB y la calibrada ganó 2.592,70 BB. La diferencia fue de 6.279,87 BB. Se registraron 918 pérdidas de 30 BB o más frente a 1.039 y 115 stacks perdidos frente a 138. La calibrada cambió 2.692 acciones de ACPC frente a 7.200 de la mezcla. La revisada también perdió 115 stacks y tuvo 890 pérdidas grandes. Su tasa quedó a 0,73 BB/100 de la calibrada con un IC de diferencia que incluye cero.

La tasa absoluta de la calibrada fue de +4,32 BB/100 contra HoldemBot, con IC del 95 % de −7,49 a +16,13. La comparación emparejada es más precisa porque ambas políticas jugaron los mismos repartos. El intervalo de la diferencia respalda el avance mientras el intervalo de la tasa absoluta todavía admite una pérdida.

Contra Final se perdió un stack más que con la mezcla y lo mismo sucedió en el generador reservado. Los resultados por configuración se conservan completos. No se eligió una nueva candidata después de ver las cifras.

## Prueba externa de G5

Dolly Calibrada perdió 3.633,14 BB en 5.000 manos contra G5. Su tasa fue de −72,66 BB/100, con IC del 95 % de −115,86 a −29,47. La pérdida contra este rival es clara en la muestra. La mezcla anterior terminó en −83,17 BB/100. El intervalo de la mejora relativa de +10,50 va de −26,93 a +47,93. No queda demostrada una mejora ni equivalencia frente a la mezcla en G5.

Cada política perdió 11 stacks. Se verificaron 100 sesiones con el saldo del proceso de G5. El adaptador interpretó como igualar una apuesta all-in ya máxima 10 veces para la mezcla y 11 para la calibrada. Este control de protocolo ya estaba en el adaptador anterior.

**Cierre recomendado.** Conservar la calibrada sin más ajustes como referencia experimental del avance confirmado. La evidencia no respalda etiquetarla como ganadora contra rivales fuertes en general ni sustituir la versión desplegada.

## Rendimiento en BB/100

| Rival | Manos por política | ACPC | Inicial | Revisada | Mezcla | Calibrada |
|---|---:|---:|---:|---:|---:|---:|
| HoldemBot | 60000 | −1,25 | −9,39 | 3,59 | −6,15 | 4,32 |
| Dolly Final | 10000 | 40,52 | 87,40 | 51,07 | 88,46 | 87,79 |
| Estable | 5000 | 185,77 | 300,75 | 193,57 | 304,79 | 301,17 |
| Cambiante | 5000 | 49,97 | 137,02 | 60,97 | 136,04 | 136,06 |
| Reservado | 5000 | 84,66 | 183,75 | 105,71 | 184,93 | 184,65 |
| G5 | 5000 | — | — | — | −83,17 | −72,66 |

## Diferencia de la calibrada respecto de cada referencia

Valores en BB/100 con IC del 95 % por rival y 98,75 % en la media del panel. Las diferencias se calculan antes del redondeo.

| Rival | Frente a mezcla | Frente a ACPC | Frente a inicial | Frente a revisada |
|---|---:|---:|---:|---:|
| HoldemBot | 10,47 [3,95 a 16,99] | 5,57 [0,02 a 11,13] | 13,71 [5,04 a 22,39] | 0,73 [−2,07 a 3,53] |
| Dolly Final | −0,68 [−4,69 a 3,34] | 47,27 [19,06 a 75,48] | 0,39 [−1,39 a 2,16] | 36,72 [11,42 a 62,02] |
| Estable | −3,62 [−13,54 a 6,30] | 115,40 [71,61 a 159,19] | 0,42 [−0,75 a 1,59] | 107,60 [65,62 a 149,58] |
| Cambiante | 0,02 [−5,89 a 5,93] | 86,09 [45,54 a 126,64] | −0,96 [−2,00 a 0,08] | 75,09 [35,02 a 115,16] |
| Reservado | −0,28 [−21,69 a 21,13] | 99,99 [52,46 a 147,52] | 0,90 [−0,45 a 2,25] | 78,94 [37,88 a 120,00] |
| Media del panel | 1,18 [−5,25 a 7,61] | 70,87 [50,80 a 90,93] | 2,89 [0,58 a 5,20] | 59,82 [41,24 a 78,39] |
| G5 externo | 10,50 [−26,93 a 47,93] | — | — | — |

## Desglose por posición y riesgo

| Rival y política | BB/100 [IC 95 %] | Neto BB | Bruto ganado | Bruto perdido | Pérdidas ≥30 BB | Stacks perdidos | Cambios / decisiones | Ciega grande | Botón |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HoldemBot · ACPC | −1,25 [−12,35 a 9,84] | −751,96 | 172669,19 | 173421,15 | 859 | 109 | 0 / 164255 | −8,05 | 5,55 |
| HoldemBot · Inicial | −9,39 [−22,85 a 4,06] | −5635,18 | 187080,03 | 192715,21 | 1127 | 149 | 10738 / 159439 | −13,49 | −5,29 |
| HoldemBot · Revisada | 3,59 [−8,05 a 15,23] | 2154,03 | 176793,19 | 174639,16 | 890 | 115 | 2077 / 162846 | 0,60 | 6,59 |
| HoldemBot · Mezcla | −6,15 [−18,43 a 6,14] | −3687,17 | 183301,20 | 186988,37 | 1039 | 138 | 7200 / 159496 | −12,91 | 0,62 |
| HoldemBot · Calibrada | 4,32 [−7,49 a 16,13] | 2592,70 | 178232,86 | 175640,16 | 918 | 115 | 2692 / 162627 | 2,04 | 6,60 |
| Dolly Final · ACPC | 40,52 [14,50 a 66,54] | 4051,83 | 30614,50 | 26562,67 | 109 | 10 | 0 / 36759 | 17,21 | 63,83 |
| Dolly Final · Inicial | 87,40 [55,26 a 119,55] | 8740,48 | 39326,81 | 30586,33 | 140 | 16 | 4741 / 35215 | 57,10 | 117,71 |
| Dolly Final · Revisada | 51,07 [26,29 a 75,86] | 5107,17 | 31967,84 | 26860,67 | 111 | 9 | 225 / 36636 | 31,44 | 70,71 |
| Dolly Final · Mezcla | 88,46 [56,63 a 120,29] | 8846,48 | 39296,81 | 30450,33 | 140 | 15 | 4720 / 35229 | 60,26 | 116,67 |
| Dolly Final · Calibrada | 87,79 [55,92 a 119,66] | 8778,98 | 39350,31 | 30571,33 | 140 | 16 | 4693 / 35226 | 57,31 | 118,27 |
| Estable · ACPC | 185,77 [101,72 a 269,82] | 9288,50 | 28086,50 | 18798,00 | 97 | 14 | 0 / 16754 | 212,74 | 158,80 |
| Estable · Inicial | 300,75 [201,21 a 400,29] | 15037,50 | 34417,50 | 19380,00 | 101 | 17 | 1534 / 16496 | 291,92 | 309,58 |
| Estable · Revisada | 193,57 [99,68 a 287,46] | 9678,50 | 28955,50 | 19277,00 | 103 | 15 | 117 / 16678 | 221,62 | 165,52 |
| Estable · Mezcla | 304,79 [205,71 a 403,87] | 15239,50 | 34642,50 | 19403,00 | 103 | 17 | 1514 / 16504 | 289,92 | 319,66 |
| Estable · Calibrada | 301,17 [201,72 a 400,62] | 15058,50 | 34425,50 | 19367,00 | 100 | 17 | 1525 / 16499 | 293,24 | 309,10 |
| Cambiante · ACPC | 49,97 [−27,76 a 127,70] | 2498,50 | 20330,00 | 17831,50 | 80 | 9 | 0 / 17162 | 14,78 | 85,16 |
| Cambiante · Inicial | 137,02 [54,90 a 219,14] | 6851,00 | 25174,00 | 18323,00 | 98 | 13 | 1659 / 16743 | 107,72 | 166,32 |
| Cambiante · Revisada | 60,97 [−14,59 a 136,53] | 3048,50 | 21022,00 | 17973,50 | 83 | 9 | 113 / 17076 | 32,14 | 89,80 |
| Cambiante · Mezcla | 136,04 [54,70 a 217,38] | 6802,00 | 25048,00 | 18246,00 | 95 | 13 | 1632 / 16760 | 111,76 | 160,32 |
| Cambiante · Calibrada | 136,06 [53,87 a 218,25] | 6803,00 | 25154,00 | 18351,00 | 98 | 13 | 1647 / 16740 | 106,28 | 165,84 |
| Reservado · ACPC | 84,66 [28,50 a 140,82] | 4233,00 | 20420,50 | 16187,50 | 87 | 7 | 0 / 16266 | −18,08 | 187,40 |
| Reservado · Inicial | 183,75 [115,37 a 252,13] | 9187,50 | 26504,00 | 17316,50 | 91 | 14 | 1320 / 15887 | 83,44 | 284,06 |
| Reservado · Revisada | 105,71 [54,42 a 157,00] | 5285,50 | 22011,50 | 16726,00 | 92 | 9 | 124 / 16188 | −8,00 | 219,42 |
| Reservado · Mezcla | 184,93 [110,22 a 259,64] | 9246,50 | 26126,00 | 16879,50 | 89 | 13 | 1266 / 15928 | 86,18 | 283,68 |
| Reservado · Calibrada | 184,65 [116,39 a 252,91] | 9232,50 | 26515,00 | 17282,50 | 90 | 14 | 1308 / 15889 | 84,38 | 284,92 |
| G5 · Mezcla | −83,17 [−127,60 a −38,73] | −4158,26 | 14256,88 | 18415,14 | 92 | 11 | 837 / 13273 | — | — |
| G5 · Calibrada | −72,66 [−115,86 a −29,47] | −3633,14 | 15042,89 | 18676,03 | 93 | 11 | 914 / 13309 | — | — |

Los brutos perdidos se presentan como magnitudes positivas. Las dos columnas de posición se expresan en BB/100. Los cambios se cuentan respecto de la propuesta de ACPC, incluidos los cambios de tamaño. Las últimas dos columnas de G5 no se calcularon en su informe.

## Propuestas de la calibrada

| Rival | Peso medio de la revisada | Sin decisión de flop | Unanimidad ACPC | Conservó ACPC ante alternativa | Solo inicial | Solo revisada | Ambas correcciones |
|---|---:|---:|---:|---:|---:|---:|---:|
| HoldemBot | 88,68 % | 22596 | 26221 | 8491 | 667 | 553 | 1472 |
| Dolly Final | 0,99 % | 621 | 4642 | 44 | 4464 | 0 | 229 |
| Estable | 0,59 % | 883 | 2573 | 19 | 1418 | 0 | 107 |
| Cambiante | 0,69 % | 770 | 2570 | 13 | 1536 | 0 | 111 |
| Reservado | 0,84 % | 1143 | 2537 | 12 | 1196 | 0 | 112 |

## Qué se validó

Se partió del [commit congelado](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/de1fa17b5012598d8154b075a852c6e62f377e92) y del [protocolo previo](PROTOCOL.md). El código de decisión, los modelos y los conteos de apertura permanecieron sin cambios. Se aisló la evaluación en otra rama. El único ajuste de juego objeto de la prueba ocurre en la primera acción del flop con dos asientos y stacks de 200 BB. La calibración emplea solo oportunidades de apertura anteriores del rival. En la primera mano el peso es 50 %. No hay adaptaciones a nombres concretos de rivales.

Se usaron 300 bloques frente a HoldemBot y 50 frente a Final. Cada bloque incluye 100 mazos en las dos posiciones. Las tres pruebas sintéticas usan 20 sesiones completas de 250 manos por entorno. Se mantienen los mazos y los asientos entre políticas y cada una genera su propio historial. Los 425.000 resultados del panel provienen de 85.000 situaciones emparejadas y 50.000 mazos nuevos. Ninguna mano del [ensayo anterior](../dolly-calibration/README.md) se incorporó al criterio de decisión.

La prueba externa de G5 usa 25 bloques adicionales, con 100 mazos y ambas posiciones por bloque. Son 2.500 mazos, 5.000 manos por versión y 10.000 resultados. Cada una de las cuatro sesiones de un bloque usa procesos separados. La réplica de la misma posición conserva la semilla de G5 y de Dolly al cambiar de versión. El adaptador contrasta el retorno informado por G5 contra el registro del simulador al terminar cada sesión. Se conserva el [adaptador del estudio original](../../scripts/g5_build.sh), incluido el ajuste de carga de tablas preflop y la inicialización del generador de azar. Se evaluó esa configuración de G5. No se inició Slumbot.

Los IC por rival se calculan con t de Student sobre bloques completos. Para los contrastes se resta primero dentro de cada bloque. Esto incorpora la dependencia entre las dos posiciones y entre manos que comparten memoria. Cada uno de los cinco entornos del panel recibe un 20 % al calcular el promedio de investigación. Se usa la varianza entre bloques de cada entorno, grados de libertad de Welch y corrección de Bonferroni para cuatro comparaciones. G5 se informa aparte. Las cifras por asiento y de riesgo son descriptivas.

Se ejecutaron 1.152 casos de regresión de 2 a 10 asientos. Se verificó el retorno desde estado guardado y la equivalencia en 1.074 casos fuera de la ruta modificada. No hay evidencia nueva sobre fuerza en mesas de 3 a 10 jugadores, torneos con ciegas crecientes, eliminación ni oponentes humanos.

## Ejecuciones

| Etapa | Commit | Ejecución | Trabajos | Máximo por trabajo |
|---|---|---|---:|---:|
| Prueba externa G5 | [8c2c30a4b](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/8c2c30a4b5b9b800cf6225d813c189b2e04f6e21) | [53199321692](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53199321692) | 25 | 512 s |
| Réplica del panel y regresiones | [b63b24efd](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/b63b24efd9e3934f2a3afffbe6cd208adf0de1e5) | [53199402950](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53199402950) | 38 válidos, 1 fallido, 1 omitido | 163 s |
| Repetición corregida e informe | [b913d4a70](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/b913d4a7025c4d1100619b41bf60ca20306e4ffb) | [53200037265](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53200037265) | 2 | 264 s |
| Auditoría independiente | [01db54839](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/01db548398bdea611dbff3ff46d2ce3bebb54568) | [53200999055](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53200999055) | 1 | 37 s |

### Incidencia corregida sin volver a jugar los cruces

En el [trabajo de regresión de dos asientos](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53199402950/job/164742807327) la copia restaurada recibió por error una semilla distinta de la original. La aserción de igualdad falló antes de iniciar la serie de 128 casos. GitHub marcó el flujo como fallido y omitió su informe, aunque los 38 trabajos restantes terminaron correctamente.

La [corrección](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/b913d4a7025c4d1100619b41bf60ca20306e4ffb) asignó la misma semilla a las dos llamadas. Se repitió solo esa regresión y el [informe de recuperación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53200037265) incorporó los 38 archivos originales y la comprobación corregida. La auditoría verifica la identidad del trabajo fallido, las huellas de los lotes y la coincidencia del código de decisión con el punto de partida.

## Datos y reproducción

- [Resultados por versión](summary.json), [comparaciones y pesos](comparison.json), [bloques del panel](blocks.csv), [G5 por bloque](g5-blocks.csv), [G5 completo](g5.csv) y [resumen de G5](g5-summary.json).
- Los archivos holdem-00.csv a holdem-11.csv conservan 5.000 situaciones cada uno, ordenadas por bloque, reparto y asiento. Los demás rivales se encuentran en [Final](paired-final.csv), [estable](paired-stable.csv), [cambiante](paired-changing.csv) y [reservado](paired-unseen.csv). Los saldos centibb del panel se expresan en centésimas de BB y el campo bb de G5 en BB. El asiento 1 es el botón.
- En las columnas initial, revision y chosen, −1 conserva ACPC, 0 se retira, 1 pasa o iguala y 2 apuesta o sube. Un cambio de importe también es una intervención. El historial de aperturas se limita a 48 oportunidades anteriores. Las pérdidas brutas se muestran en magnitud positiva, las pérdidas grandes incluyen las de exactamente 30 BB y un stack representa 200 BB.
- Para recalcular desde los datos versionados, ejecutar en Actions `python scripts/confirm_verify.py` con Python 3.11, NumPy 2.4.6 y SciPy 1.17.1. El [verificador](../../scripts/confirm_verify.py) comprueba saldos, intervalos, emparejamientos y pesos. Con `--archives` usa acceso de lectura a Actions y coteja los 66 ZIP del [manifiesto](sources.json) mientras se conserven. Incluyen el ajuste congelado de origen.
- Para repetir las simulaciones, adaptar el filtro de rama en una copia aislada de los flujos de [G5](../../.github/workflows/dolly-confirm-g5.yml) y del [panel](../../.github/workflows/dolly-confirm-panel.yml). Si caduca el ajuste original, regenerarlo con el [flujo de calibración](../../.github/workflows/dolly-calibration-fit.yml), conservar sus parámetros y comprobar que coincide con los archivos congelados. Actualizar el identificador del ajuste de origen en el flujo del panel y registrar los nuevos artefactos en otro manifiesto antes de la [auditoría](../../.github/workflows/dolly-confirm-verify.yml).
