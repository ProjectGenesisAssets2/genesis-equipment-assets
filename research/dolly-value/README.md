# Dolly 2.0 · decisión por valor y transferencia

Rama de investigación `research-dolly-value-20261231`, creada a partir de [63f189155b52](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/63f189155b52f01fd5785a5b8da4eb0c4e6e29a3). Ningún cambio en la rama de publicación. Todos los experimentos con fichas virtuales se ejecutaron en GitHub Actions. Ninguna conexión nueva con Slumbot.

**Decisión.** Conservar los pesos en investigación. Value gana más en los paneles sintéticos y rinde peor que Downside en los duelos. Risk reduce parte de las pérdidas de stack a costa del saldo. El ajuste de pagos no resolvió el problema. No hay evidencia de superioridad integral ni resultado nuevo frente a Slumbot.

[Reconstrucción de las campañas y del problema de los pagos](SLUMBOT.md) · [Protocolo inicial](PROTOCOL.md) · [Segundo ensayo](SECOND.md) · [Intervención en el botón](opening.md) · [Pagos](CALL.md) · [Control sin penalización](ABLATION.md)

## La decisión que cambia de signo

Al completar desde el botón, enfrentar una subida a 3 BB y pagar, Downside obtuvo **+3,87 BB por pago frente a retirarse** en la calibración sintética a 200 BB y **−1,23** en el archivo de Slumbot. El signo persiste después de dar el mismo peso a las clases de cartas iniciales compartidas. El rival y la continuación de las apuestas importan. Con esta composición de entrenamiento, el aprendizaje por retorno de la propia política recibe una señal favorable a los pagos que perdieron dinero en el archivo.

Este hallazgo es exploratorio. Las cartas privadas rivales se desconocen. La secuencia se investigó después de ver las pérdidas. El control de cartas no elimina toda selección y las trayectorias divergentes no permiten reconstruir las respuestas externas.

## Qué se implementó

* [Value](../../scripts/dolly_value.py) estima diferencias contra pagar o pasar en el mismo reparto con el mismo prefijo de acciones. Compara cada acción con la propuesta de 076 dentro de tres ajustes por bloques, penaliza el desacuerdo y puede volver a decidir en las calles siguientes. Entrenamiento de 213.230 decisiones en 70.500 repartos y calibración en otros 23.500. Se añadieron 40.000 repartos a los paneles anteriores. El registro de manos puede contener cero decisiones si nadie llega a actuar contra Dolly. La selección en desarrollo solo puntúa la primera desviación porque el resto de la historia cambia.
* Single usa los mismos pesos y admite una única desviación. En el primer ensayo, volver a decidir mejoró 37,60 BB/100 [16,54 a 58,67] en los 18 paneles, 24,67 [4,77 a 44,57] contra HoldemBot y empeoró 18,19 [1,13 a 35,25] contra Final. La continuación de las etiquetas de Value sigue siendo 076 y puede no representar bien los nuevos estados.
* [Risk](../../scripts/value_risk_fit.py) modifica el objetivo de aprendizaje con una penalización cuadrática sobre el saldo negativo. Se calibró de nuevo con retorno real. Se eligió lambda 3 frente a 1 en Value y exposición 0 en ambos. El criterio de desarrollo pasó de +48,07 a −38,12. En el segundo duelo contra Final, Risk perdió 10 stacks y Value 139, con medias respectivas de −58,36 y −39,75 BB/100. La diferencia entre ambas medias tiene un intervalo que cruza cero. Contra Downside el deterioro sí fue claro.
* [Call](../../scripts/dolly_call.py) aprende con trayectorias de Downside. Solo compara pagar con la retirada cuando ambas acciones son legales y hay coste. Un único modelo para todas las calles y de dos a diez jugadores. El resultado de retirarse es el negativo de lo aportado. Se ajustaron 56.728 decisiones de pago en 75.000 manos sintéticas y se reservaron 25.000 para calibrar. Lambda 4 produjo cero cambios en desarrollo y en el archivo. Raw elimina la penalización de ese mismo ajuste y es un control de diagnóstico.

Cada política experimental usa un solo conjunto de pesos por todos los tamaños de mesa. Son comparaciones entre versiones congeladas. Ninguna política selecciona una personalidad según el rival. El estimador recibe cartas propias, cartas comunitarias, acciones públicas, precios, fichas y resúmenes de la historia, sin consultar el mazo ni las cartas rivales. La evaluación de la liquidación sí usa la información completa del simulador.

## Resultados de los tres ensayos

Las cifras son BB/100. El contraste principal de transferencia es cada candidata frente a Downside en HoldemBot. Las demás diferencias ayudan al diagnóstico. La comparación con Final en la última columna corresponde al duelo directo con Final como adversario.

| Ensayo | Política | Estables | Cambiantes | Conjunto | Otra familia | HoldemBot | Duelo con Final |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | value | 951,43 | 756,65 | 854,04 | 325,13 | 52,89 | −38,13 |
| 1 | single | 894,74 | 738,14 | 816,44 | 321,94 | 28,22 | −19,94 |
| 1 | downside | 584,29 | 583,10 | 583,70 | 293,22 | 77,49 | 23,13 |
| 1 | ev | 928,18 | 770,14 | 849,16 | 324,72 | −8,57 | 33,22 |
| 1 | final | 398,32 | 271,33 | 334,83 | 190,55 | 27,05 | 0,00 |
| 1 | 076 | 582,57 | 510,10 | 546,34 | 237,41 | −54,51 | −43,08 |
| 2 | risk | 608,61 | 481,20 | 544,90 | 360,34 | 8,52 | −58,36 |
| 2 | value | 880,90 | 632,96 | 756,93 | 414,90 | 33,14 | −39,75 |
| 2 | downside | 654,95 | 532,73 | 593,84 | 350,68 | 79,57 | 11,49 |
| 2 | ev | 883,83 | 620,17 | 752,00 | 363,45 | −8,83 | 3,15 |
| 2 | final | 364,14 | 249,68 | 306,91 | 237,64 | 18,96 | 0,00 |
| 2 | 076 | 584,63 | 429,37 | 507,00 | 311,88 | −72,12 | −35,34 |
| 3 | call | 635,04 | 553,19 | 594,11 | 394,72 | 72,39 | 18,74 |
| 3 | raw | 620,99 | 549,93 | 585,46 | 388,81 | 77,16 | 19,44 |
| 3 | value | 895,93 | 683,88 | 789,91 | 437,49 | 41,97 | −62,43 |
| 3 | downside | 635,04 | 553,19 | 594,11 | 394,77 | 72,39 | 18,74 |
| 3 | ev | 887,06 | 705,64 | 796,35 | 417,13 | −14,91 | 17,84 |
| 3 | final | 419,95 | 255,13 | 337,54 | 210,88 | 19,48 | 0,00 |
| 3 | 076 | 625,77 | 454,73 | 540,25 | 312,92 | −71,47 | −42,39 |

| Ensayo y candidata | Diferencia frente a Downside en HoldemBot, IC 95 % | En el duelo con Final, IC 95 % | Stacks perdidos contra HoldemBot, candidata / Downside | Stacks perdidos contra Final, candidata / Downside |
|---|---:|---:|---:|---:|
| 1 · value | −24,60 [−78,67 a 29,47] | −61,26 [−107,22 a −15,30] | 82 / 57 | 146 / 34 |
| 2 · risk | −71,04 [−119,81 a −22,28] | −69,85 [−98,33 a −41,37] | 42 / 52 | 10 / 25 |
| 3 · call | 0,00 [0,00 a 0,00] | 0,00 [0,00 a 0,00] | 55 / 55 | 23 / 23 |

### Valor de la misma política congelada en tres muestras

Análisis combinado exploratorio de Value, con estratos separados por ensayo y configuración. Se muestran todas las muestras. Se reportan intervalos t aproximados del 95 % sin corrección por comparaciones múltiples.

| Entorno | Value | Downside | Value menos Downside | Value menos EV | Value menos 076 |
|---|---:|---:|---:|---:|---:|
| 18 paneles | 800,29 [763,17 a 837,41] | 590,55 [565,59 a 615,51] | 209,74 [180,28 a 239,20] | 1,12 [−23,00 a 25,24] | 269,10 [242,41 a 295,78] |
| Familia alternativa | 392,51 [361,08 a 423,94] | 346,22 [321,53 a 370,91] | 46,28 [20,90 a 71,66] | 24,07 [−0,76 a 48,90] | 105,11 [81,12 a 129,09] |
| HoldemBot | 42,66 [17,46 a 67,87] | 76,48 [48,90 a 104,06] | −33,82 [−62,87 a −4,76] | 53,43 [10,82 a 96,05] | 108,70 [85,35 a 132,04] |
| Duelo con Final | −46,77 [−76,93 a −16,61] | 17,79 [0,93 a 34,64] | −64,56 [−93,77 a −35,35] | −64,84 [−91,98 a −37,70] | −6,50 [−36,60 a 23,60] |

Los contrastes de la variante Raw frente a Downside en el tercer ensayo fueron 4,77 [−0,78 a 10,33] en HoldemBot, 0,70 [−3,45 a 4,85] contra Final y −8,65 [−13,65 a −3,65] en el conjunto sintético de 18 paneles.

Cada ensayo usa 81.000 repartos sintéticos por política, divididos en 27 configuraciones de 3.000 manos. Los paneles 0 a 8 son estables, 9 a 17 cambiantes y 18 a 26 de otra familia, en orden de 2 a 10 jugadores. La familia alternativa tiene semillas nuevas pero su diseño era conocido de investigaciones anteriores. Los duelos usan 5.000 mazos por rival jugados desde ambos asientos, 10.000 manos por política y rival. Cada ensayo reúne 91.000 mazos distintos. Los dos primeros evaluaron seis políticas y el tercero siete, en total 1.919.000 trayectorias sobre 273.000 mazos distintos. Los 10.000 botones adicionales del experimento de apertura se analizan por separado.

Los IC usan diferencias emparejadas por bloque de memoria de 250 manos por panel o 100 mazos por duelo. Se verificaron las huellas de 141 CSV de ensayo y 20 CSV de apertura, los resultados brutos, los recuentos y los intervalos. Las tablas contienen también diferencias de stacks, saldos, ganancias y pérdidas brutas, pérdidas de al menos 30 BB y cambios de decisión. Una misma mano puede registrar más de un cambio en Value.

Ensayo 1 [CSV](v1/results.csv) · [JSON](v1/results.json) · [Auditoría](v1/shadow.json)  
Ensayo 2 [CSV](v2/results.csv) · [JSON](v2/results.json) · [Auditoría](v2/shadow.json)  
Ensayo 3 [CSV](v3/results.csv) · [JSON](v3/results.json) · [Auditoría](v3/shadow.json)

En la tercera muestra, Call y Downside solo difirieron en una fila de las 81.000 por política en los paneles y en ninguna de las 20.000 de duelos. Por eso el intervalo emparejado de cero en estos duelos indica falta de variación observada. No es una garantía de equivalencia fuera de muestra. Los 99 archivos de sesiones se reprodujeron sin discrepancias en las 30.397 decisiones de Downside. Value coincidió en la trayectoria completa de 3.082 manos y Risk en 4.206. Call coincidió en las 9.900. Solo se usó la primera divergencia de cada mano. Si se cambia a una subida, las acciones siguientes del archivo dejan de ser válidas para esa política.

La métrica sintética sobre los 18 paneles sobrestima la utilidad de Value como sustituta de Downside en los dos duelos. Contra HoldemBot ambas políticas ganaron fichas en el agregado. En el duelo directo contra Final cambió el signo del saldo. La prueba de transferencia rechaza recomendar el cambio. La diferencia agregada de Value frente a EV en los 18 paneles tampoco basta para declarar una mejora sobre EV.

## Intervención sobre el mismo botón

En otros 5.000 botones por rival se modificó exclusivamente la primera acción cuando Downside completaba. Solo la trayectoria original actualizó la memoria entre manos. Se usaron 4.115 oportunidades ante HoldemBot y 4.780 ante Final. Las demás manos cuentan con efecto cero.

| Cambio frente a completar | HoldemBot, BB por 100 botones | Final, BB por 100 botones |
|---|---:|---:|
| Retirarse | −75,61 [−140,17 a −11,05] | −45,64 [−71,40 a −19,88] |
| Subir a 2 BB | −15,04 [−81,43 a +51,35] | +26,80 [−3,61 a +57,21] |
| Subir a 3 BB | −33,86 [−101,87 a +34,15] | +1,18 [−16,51 a +18,87] |

No se justifica imponer ninguno de los tres cambios en todas las aperturas. La prueba de apertura no estima el efecto de una política que modifique también las decisiones posteriores o la memoria. [Resultados y huellas](verification.json).

## Qué hacer con la evidencia

El siguiente cambio de arquitectura debería condicionar el valor de continuar a la distribución de respuestas observadas ante la apuesta concreta. El actual resumen de agresividad no identifica qué manos representa una subida, si el agresor continúa presionando ni con qué frecuencia paga una resubida. La equity contra cartas uniformes tampoco lo identifica.

Para aislarlo, conviene generar durante el entrenamiento rivales que compartan frecuencia de subidas y difieran en la composición de esas subidas, la continuidad por calle y la respuesta a apuestas grandes. Reservar combinaciones completas para el examen. Estimar probabilidades a partir de oportunidades públicas por importe y calle, con regularización al tener pocos datos. Medir las predicciones fuera de muestra junto al retorno por bloque. El beneficio frente a una sola familia y el recuento de stacks por sí solos no bastan para elegir la nueva política. [Comprobación reproducible de transferencia](../../scripts/value_transfer.py) · [Resultado](transfer.json).

## Ejecuciones y reproducción

| Etapa | Commit | GitHub Actions |
|---|---|---|
| Generación de alternativas | [af6c947bff](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/af6c947bff341fe09358237be08ce8d810aa3271) | [52977215880](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52977215880) |
| Ajuste Value | [ef066c4a21](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/ef066c4a2136b39c450dd5410e99701fd53909b3) | [52977526564](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52977526564) |
| Ensayo 1 | [dbbb5a507b](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/dbbb5a507bd3bd128ee7cb2c07ee4fc28868f7c0) | [52977881927](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52977881927) |
| Archivo con Value | [fcfa01e20b](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/fcfa01e20ba2e48f24e25d8e8727ecbf4ad10f57) | [52978026812](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52978026812) |
| Ajuste Risk | [a7a05733c1](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/a7a05733c1b646b363a122df3692ec2f8801e609) | [52978411188](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52978411188) |
| Ensayo 2 | [4fe5d4f020](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/4fe5d4f020e2974bbecf12b3ecd4585e692d983b) | [52978604093](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52978604093) |
| Archivo con Risk | [4fe5d4f020](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/4fe5d4f020e2974bbecf12b3ecd4585e692d983b) | [52978604178](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52978604178) |
| Decisión de apertura | [3f105071a9](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/3f105071a9d9ebe450097af281f41afacbcae81c) | [52979205920](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52979205920) |
| Trayectorias de Downside | [8c3ff1f95c](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/8c3ff1f95c1031a412d5f046eb9365b9805bcb2f) | [52979762614](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52979762614) |
| Ajuste Call | [64b568d810](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/64b568d8107886d543e37b35ad34de29c3a1278d) | [52980078866](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52980078866) |
| Ensayo 3 | [17fa22dcee](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/17fa22dceecf7591c6bdbd717552fac0d1ba2d1b) | [52980214013](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52980214013) |
| Archivo con Call | [17fa22dcee](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/17fa22dceecf7591c6bdbd717552fac0d1ba2d1b) | [52980214023](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52980214023) |

* Los flujos versionados de cada commit fijan dependencias, semillas, límites de 20 minutos o menos por trabajo, modelos y matrices. HoldemBot se fija en [0b39291ff8e9](https://github.com/JishnuJetwani/HoldemBot/commit/0b39291ff8e971041594ce351dd21c263c024f50). Los trabajos de auditoría leen archivos existentes. No hace falta iniciar una campaña en línea para reproducir las estadísticas.
* Para los ajustes de Value y Risk se usan los artefactos de [generación anterior](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52599044044) y de generación de alternativas. Los JSON de fuentes y calibración se guardan en v1, v2 y v3. Los artefactos de Actions pueden caducar. Si se regeneran, actualizar los identificadores en una rama aparte y comprobar las huellas.
* Para recalcular los ensayos, el verificador toma los ZIP de cada matriz sin extraer con prefijos v1-, v2- y v3-, incluido results.zip en cada grupo. Los 20 de intervención llevan el prefijo op-. Ejecutar `python scripts/value_verify.py` con NumPy y SciPy. El control coteja las huellas de los CSV, intervalos, brutos, saldos, recuentos, coincidencia de mazos y ausencia de repetición entre ensayos. El resumen combinado es un análisis posterior de las versiones comunes a las tres muestras.
* Para el archivo externo guardar los tres informes como base.zip, ev.zip y down.zip. Ejecutar `python scripts/value_archives.py` y `python scripts/value_gaps.py`. Para `python scripts/value_line.py` se usan además los 99 ZIP de Downside con nombres dd0.zip a dd99.zip excepto dd95.zip, los ZIP de llamadas de entrenamiento tr-calls-0.zip a tr-calls-7.zip y el ajuste cfit.zip. Para repetir la decisión estadística con las tablas guardadas basta `python scripts/value_transfer.py`.
* Pesos congelados en [value-model.json](../../value-model.json), [value-risk.json](../../value-risk.json) y [value-call.json](../../value-call.json). Los flujos validan los SHA-256. El modelo de pago conserva la propuesta [Downside](../../ev-downside.json). Los cambios se encuentran solo en esta rama.
