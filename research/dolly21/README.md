# Dolly 2.1 · evaluación del agente académico

**Estado experimental.** La estimación de la fracción ganada al mostrar las cartas mejoró en promedio en el diagnóstico sintético. Ninguna de las dos versiones acreditó superioridad frente a Downside en el contraste principal contra HoldemBot. La versión de publicación permanece en [4c879b6a82](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/4c879b6a82e7437f418e8636c839fe11c83953cc). El punto de partida de investigación fue [56aca0f7f4](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/56aca0f7f43cec51c105fd4704d4705af08cdf2b).

[Arquitectura y guía de reproducción](ARCHITECTURE.md) · [Agente](../../scripts/dolly21.py) · [Pesos iniciales](../../dolly21.json) · [Pesos robustos](../../dolly21-robust.json) · [Rangos](../../dolly21-range.json) · [Resultados por configuración](configs.csv) · [Auditoría independiente](audit.json)

La política parte de Downside, pondera combinaciones de cartas rivales según las apuestas anteriores y aprende cuánto cambia la liquidación si sustituye una propuesta. Se entrenó contra rivales sintéticos elegidos mediante dos generaciones de búsqueda, rivales generados de nuevo y adversarios históricos. El modelo es compartido entre mesas de 2 a 10 jugadores. Los dos ajustes representan ensayos consecutivos. No hay selección de personalidad durante el juego.

En los dos exámenes se probó el saldo contra HoldemBot con el mismo rival congelado, cartas iguales por política, ambos asientos y 200 BB de profundidad. También se hizo un duelo directo contra Final. La tabla muestra BB/100 y diferencias emparejadas respecto de Downside. Las cifras se redondean a dos decimales una vez calculadas las diferencias. Los IC aproximados del 95 % usan bloques de memoria de 100 mazos en los duelos y 250 manos por configuración en los paneles. Cada duelo tiene 5.000 mazos jugados desde ambos asientos. Las otras comparaciones son exploratorias, sin ajuste por multiplicidad. En cada examen, estables y cambiantes ya están incluidos en el agregado de 18 paneles. Los stacks de las simulaciones multijugador varían entre 20 y 200 BB. Un stack perdido no siempre equivale a la misma cantidad de fichas.

## Primer examen

[Protocolo](PROTOCOL.md) · [Pesos y controles fijados](EVALUATION.md) · [CSV](initial/results.csv) · [JSON](initial/results.json) · [Duelo por posición](initial/hu.json)

| Entorno | Manos por política | 2.1 | Downside | Diferencia e IC 95 % | Stacks perdidos de 2.1 / Downside |
|---|---:|---:|---:|---:|---:|
| HoldemBot | 10.000 | 51,96 | 64,15 | −12,19 [−53,80 a 29,42] | 119 / 68 |
| Duelo contra Final | 10.000 | −72,82 | −10,58 | −62,24 [−96,99 a −27,49] | 85 / 43 |
| Estables | 27.000 | 865,45 | 679,80 | 185,65 [138,78 a 232,51] | 1783 / 705 |
| Cambiantes | 27.000 | 731,22 | 567,27 | 163,95 [119,20 a 208,70] | 1460 / 662 |
| Estables y cambiantes | 54.000 | 798,33 | 623,54 | 174,80 [142,68 a 206,92] | 3243 / 1367 |
| Familia alternativa | 27.000 | 431,52 | 341,08 | 90,43 [55,91 a 124,95] | 1264 / 708 |
| Presión | 27.000 | 311,60 | 147,93 | 163,67 [108,39 a 218,96] | 1672 / 295 |

En los 18 paneles históricos se ganó más que Downside y 076. Frente a EV la diferencia fue −27,32 BB/100 [−65,58 a +10,93]. La mejora sobre Downside se redujo o invirtió en los duelos. Contra Final la regresión superó el umbral estadístico establecido. En el grupo de manos en que la corrección convirtió una retirada en un pago, el saldo emparejado fue 2.948 BB inferior al de Downside contra HoldemBot. En las correcciones que pasaron a una subida máxima, fue 3.611 BB inferior contra Final. Son desgloses descriptivos. Las trayectorias previas y la memoria de los jugadores pueden diferir incluso sobre un mismo mazo.

| Política | 18 paneles | Otra familia | Presión | HoldemBot | Duelo con Final |
|---|---:|---:|---:|---:|---:|
| 2.1 inicial | 798,33 | 431,52 | 311,60 | 51,96 | −72,82 |
| Sin equity posterior | 787,50 | 432,99 | 310,17 | 46,63 | −77,36 |
| Sin adversarios seleccionados | 795,05 | 420,22 | 292,82 | 55,23 | −70,78 |
| downside | 623,54 | 341,08 | 147,93 | 64,15 | −10,58 |
| value | 817,52 | 381,69 | 307,76 | 66,15 | −75,73 |
| ev | 825,66 | 357,23 | 218,73 | 3,73 | −46,51 |
| final | 359,92 | 205,79 | 261,50 | 15,07 | 0,00 |
| 076 | 594,41 | 254,01 | 239,88 | −49,68 | −42,39 |

Al retirar las variables de equity posterior y volver a entrenar, la diferencia de la versión completa contra HoldemBot fue +5,33 [−26,38 a +37,04]. Al excluir del ajuste el tercio de datos adversariales fue −3,27 [−46,04 a +39,49]. No quedó demostrada una ventaja económica aislada de esos componentes.

## Segundo examen en repartos independientes

[Hipótesis robusta](ROBUST.md) · [CSV](robust/results.csv) · [JSON](robust/results.json) · [Duelo por posición](robust/hu.json)

El segundo ajuste sustituyó la mezcla de entornos por tres estimaciones de ventaja separadas. Para modificar una decisión se exige ventaja positiva en las tres y se maximiza su peor valor. En calibración cambió la propuesta en 2.167 manos, frente a las 3.476 de la primera variante. No se incorporaron manos del primer examen a los datos de ajuste.

| Entorno | Manos por política | 2.1 | Downside | Diferencia e IC 95 % | Stacks perdidos de 2.1 / Downside |
|---|---:|---:|---:|---:|---:|
| HoldemBot | 10.000 | 44,25 | 40,93 | 3,32 [−30,13 a 36,76] | 86 / 57 |
| Duelo contra Final | 10.000 | −52,78 | −41,16 | −11,62 [−47,28 a 24,04] | 66 / 39 |
| Estables | 27.000 | 742,15 | 621,46 | 120,69 [79,38 a 162,00] | 1309 / 738 |
| Cambiantes | 27.000 | 709,20 | 624,23 | 84,96 [49,89 a 120,04] | 1052 / 640 |
| Estables y cambiantes | 54.000 | 725,67 | 622,85 | 102,83 [75,93 a 129,72] | 2361 / 1378 |
| Familia alternativa | 27.000 | 366,19 | 325,65 | 40,54 [12,83 a 68,26] | 1035 / 728 |
| Presión | 27.000 | 283,59 | 129,17 | 154,42 [108,67 a 200,17] | 1465 / 297 |

| Política | 18 paneles | Otra familia | Presión | HoldemBot | Duelo con Final |
|---|---:|---:|---:|---:|---:|
| 2.1 robusta | 725,67 | 366,19 | 283,59 | 44,25 | −52,78 |
| 2.1 inicial | 798,95 | 430,08 | 289,30 | 33,54 | −56,46 |
| downside | 622,85 | 325,65 | 129,17 | 40,93 | −41,16 |

El ajuste robusto redujo las correcciones ante HoldemBot de 3.181 a 1.601 y los stacks perdidos de 102 a 86 en los mismos mazos de la segunda prueba. Downside perdió 57. El aumento frente a Downside fue de 0,29 stacks por 100 manos [0,16 a 0,42]. Ante Final se perdieron 66 stacks frente a 60 del ajuste inicial y 39 de Downside. La diferencia de saldo frente a Downside incluye cero en los dos duelos. La robustez no quedó acreditada.

Las medias de ambos ajustes superaron a las de Downside en las 36 celdas sintéticas de sus respectivos exámenes. El IC individual excluyó cero a favor de 2.1 en 17 celdas del primero y en 14 del segundo. No implica que todas las celdas mejoren de forma concluyente. Entre los dos ajustes, usando los mismos repartos del segundo examen, el robusto cedió 73,27 BB/100 [39,54 a 107,01] en los 18 paneles y 63,89 [34,04 a 93,74] en la familia alternativa.

**Decisión técnica.** Mantener ambos ajustes como evidencia de investigación. No reemplazar la versión publicada. Para el siguiente ensayo conviene revisar las oportunidades en que una retirada pasa a ser un pago y comprobar qué rivales castigan esas continuaciones. El archivo externo muestra pérdidas en una secuencia de pagos que ambos ajustes conservan cuando llegan a ese punto. La política actual solo puede cambiar una decisión por mano. Para investigar por separado el precio de abrir y el de continuar, la siguiente prueba debería comparar planes completos de apertura y respuesta sobre repartos sintéticos iguales, con las acciones rivales generadas de nuevo después de cada cambio. Las manos históricas deben seguir separadas del entrenamiento.

Cada examen contiene 118.000 mazos, con 128.000 trayectorias por política. Hay 1.024.000 trayectorias del primer examen y 384.000 del segundo sobre 236.000 mazos distintos. Se muestran los dos exámenes por separado porque el cambio metodológico se decidió tras el primero.

## Precisión de los rangos

La prueba usó 43.200 repartos nuevos. Se registró una predicción por mano en el primer punto en que Dolly enfrentó una subida o apuesta con precio positivo en esa calle, si se presentó. Hubo 24.511 situaciones. Se congeló el grupo de jugadores activos y se puntuó su fracción de pozo al mostrar las cartas sin nuevas apuestas en el simulador. Se promediaron los errores por bloque y configuración. Un error cuadrático menor es preferible.

| Estimador | Error cuadrático medio | Diferencia del modelo ponderado frente a la referencia, IC 95 % |
|---|---:|---:|
| Rango condicionado, 64 muestras | 0,172907 | — |
| Uniforme, mismas 64 muestras | 0,176992 | −0,004084 [−0,005018 a −0,003151] |
| Uniforme, 384 muestras | 0,174391 | −0,001484 [−0,002723 a −0,000244] |

Hay una regresión localizada. Ante los rivales de presión, la diferencia de error contra el estimador uniforme de 384 muestras fue +0,001647 [+0,000384 a +0,002910]. En la familia alternativa fue −0,008244 [−0,010630 a −0,005857]. La mejora media no se mantiene en cada entorno. Se trata de un diagnóstico de predicción, separado de la rentabilidad.

## Rivales entrenados para castigar a una política concreta

Se buscó una respuesta a cada política y se la enfrentó a ambas en otros 10.800 mazos por cruce, conservando los mismos mazos y posiciones. La batería usa el primer ajuste y se describe en el [protocolo de presión](STRESS.md).

| Rival preparado contra | 2.1 inicial | Downside | Diferencia en BB/100, IC 95 % | Stacks perdidos de 2.1 / Downside |
|---|---:|---:|---:|---:|
| 2.1 inicial | 259,41 | 180,26 | +79,15 [−17,52 a +175,82] | 801 / 154 |
| Downside | 153,11 | 104,89 | +48,22 [−39,96 a +136,40] | 779 / 125 |

Los intervalos incluyen cero. Las respuestas están limitadas a la familia del generador y no constituyen una cota de explotabilidad.

## Slumbot y el pago que motivó la investigación

[Diagnóstico anterior](../dolly-value/SLUMBOT.md) · [Reproducción inicial](initial/shadow.json) · [Reproducción robusta](robust/shadow.json)

La [campaña histórica de Downside](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52600904444) quedó incompleta, con 99 sesiones verificadas, 9.900 manos y −71,60 BB/100. La [referencia histórica](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52353009957) es −36,81 BB/100 en 10.000 manos. Se reprodujeron exactamente las 30.397 decisiones originales. Se contrastó cada versión hasta la primera divergencia de cada mano, siempre con la memoria de las manos históricas anteriores. No se inició ninguna partida nueva contra Slumbot.

| Medida | Downside | 2.1 inicial | 2.1 robusta |
|---|---:|---:|---:|
| Aperturas pasivas en 4.950 botones | 3.947 | 4.387 | 4.668 |
| Aperturas all-in | 100 | 115 | 184 |
| Aperturas a 2 o 3 BB | 15 | 18 | 2 |
| Manos con trayectoria íntegra coincidente | 9.900 | 6.945 | 7.884 |
| Pagos repetidos de los 1.537 cuestionados | 1.537 | 1.526 | 1.504 |

En los otros 11 y 33 casos respectivamente cambió la apertura. Al llegar al mismo punto de decisión, los dos ajustes volvieron a pagar en todas esas manos. No se corrigió la secuencia de completar la ciega, enfrentar la subida a 3 BB y pagar. Una apuesta distinta deja sin observar la respuesta de Slumbot. Los números de la tabla no equivalen a resultados de una nueva campaña.

## Contabilidad y fuentes

Los archivos incluyen el saldo neto, brutos, pérdidas de al menos 30 BB, stacks, intervenciones y volumen. Las correcciones de 2.1 se cuentan aparte de las modificaciones heredadas de Downside. Las diferencias se calculan antes del redondeo.

### Primer examen

| Prueba | Política | Neto | Bruto ganado | Bruto perdido | Pérdidas ≥30 BB | Stacks | Correcciones de 2.1 |
|---|---|---:|---:|---:|---:|---:|---:|
| HoldemBot | d21 | 5195,50 | 55376,00 | 50180,50 | 241 | 119 | 3145 |
| HoldemBot | downside | 6414,50 | 37372,00 | 30957,50 | 112 | 68 | 0 |
| Duelo con Final | d21 | −7282,00 | 19429,00 | 26711,00 | 101 | 85 | 1503 |
| Duelo con Final | downside | −1058,00 | 19154,00 | 20212,00 | 99 | 43 | 0 |
| 18 paneles | d21 | 431100,54 | 764346,04 | 333245,50 | 2275 | 3243 | 22444 |
| 18 paneles | downside | 336710,25 | 513815,75 | 177105,50 | 1124 | 1367 | 0 |
| Otra familia | d21 | 116509,58 | 249877,08 | 133367,50 | 905 | 1264 | 11021 |
| Otra familia | downside | 92092,75 | 178003,75 | 85911,00 | 566 | 708 | 0 |
| Presión | d21 | 84132,29 | 245956,29 | 161824,00 | 1219 | 1672 | 10035 |
| Presión | downside | 39940,08 | 87258,08 | 47318,00 | 239 | 295 | 0 |

### Segundo examen

| Prueba | Política | Neto | Bruto ganado | Bruto perdido | Pérdidas ≥30 BB | Stacks | Correcciones de 2.1 |
|---|---|---:|---:|---:|---:|---:|---:|
| HoldemBot | robust | 4424,50 | 40607,50 | 36183,00 | 120 | 86 | 1601 |
| HoldemBot | downside | 4093,00 | 32524,50 | 28431,50 | 89 | 57 | 0 |
| Duelo con Final | robust | −5278,00 | 17845,00 | 23123,00 | 92 | 66 | 876 |
| Duelo con Final | downside | −4116,00 | 14316,00 | 18432,00 | 83 | 39 | 0 |
| 18 paneles | robust | 391864,25 | 642968,25 | 251104,00 | 1710 | 2361 | 11819 |
| 18 paneles | downside | 336337,75 | 515300,25 | 178962,50 | 1150 | 1378 | 0 |
| Otra familia | robust | 98870,92 | 211290,92 | 112420,00 | 774 | 1035 | 5207 |
| Otra familia | downside | 87924,25 | 179635,75 | 91711,50 | 619 | 728 | 0 |
| Presión | robust | 76569,92 | 215575,92 | 139006,00 | 1018 | 1465 | 7012 |
| Presión | downside | 34875,50 | 82757,00 | 47881,50 | 247 | 297 | 0 |

### Ejecuciones en GitHub Actions

| Etapa | Commit | Ejecución |
|---|---|---|
| Búsqueda de rivales | [522132cb9c](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/522132cb9ca1724dcadb00cc3f1455a3e33f7eee) | [52982470201](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52982470201) |
| Continuaciones emparejadas | [50091e7faa](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/50091e7faa33c7f5c5921d3b2a0a2537fc16df42) | [52982743451](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52982743451) |
| Ajuste inicial | [b0122f5c74](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/b0122f5c746a3599b9717e1dca5841d50e366642) | [53026031767](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53026031767) |
| Primer examen | [7f419540de](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/7f419540de2a194c7ce6c54d1340fc1b983ab8fa) | [53026320328](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53026320328) |
| Predicción de rangos | [36e72c23a2](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/36e72c23a22f50c5db63f0c9b7ad793aea779d2f) | [53026528546](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53026528546) |
| Reproducción inicial | [8f00b15d5d](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/8f00b15d5d6a97907e79e9b4571f560e0029d12f) | [53026406645](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53026406645) |
| Prueba cruzada | [c2829a3304](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/c2829a3304093615ed6f0a3c83d4726308400b29) | [53026873167](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53026873167) |
| Ajuste robusto | [016c987d4d](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/016c987d4d5dca7ffb5652f0a7939ff0990a88a8) | [53027140013](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53027140013) |
| Segundo examen | [fec20c1531](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/fec20c1531bd19f23347f759977b29b61065c737) | [53027307001](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53027307001) |
| Reproducción robusta | [fec20c1531](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/fec20c1531bd19f23347f759977b29b61065c737) | [53027306941](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53027306941) |
| Verificación | [fffe2f65e9](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/fffe2f65e94df34e358e851853623fd4c7e0032c) | [53027965251](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53027965251) |

[Huella de los archivos](artifacts.json) · [Configuración del auditor](runs.json) · [Código del auditor](../../scripts/d21_verify.py) · [Generación de métricas](../../scripts/d21_results.py)

Las 11 ejecuciones finalizaron con éxito. Se verificaron 177 trabajos de GitHub Actions, con un máximo observado de 4 minutos y 19 segundos por trabajo. La auditoría identificó 176 archivos ZIP de entrada. El segundo cálculo sobre esos archivos reprodujo el CSV por configuración byte por byte. Las desviaciones numéricas absolutas en los JSON de métricas fueron inferiores a 0,000000002. La rama experimental no publica ni sustituye modelos desplegados.