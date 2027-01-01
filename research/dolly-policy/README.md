# Dolly · Entrenamiento con decisiones alternativas en el flop

**Decisión.** Mantener Dolly ACPC como referencia. La primera candidata mejoró dos veces frente a Dolly Final y a los tres entornos sintéticos. La revisión consiguió un saldo positivo en el segundo cruce contra HoldemBot. En ninguno de los dos exámenes se pudo establecer una ventaja sobre ACPC frente a HoldemBot con el criterio fijado. No se avanzó a G5 ni se reinició Slumbot. Ninguna candidata se integró al juego.

## Qué se pudo comprobar

1. **La mejora depende del rival.** La primera candidata ganó 45,45 y 46,09 BB/100 adicionales frente a Final en los dos exámenes independientes. En el segundo pasó de 6 stacks perdidos con ACPC a 23. En HoldemBot su diferencia fue de −12,51 y −2,76 BB/100 respectivamente. Las dos estimaciones frente a HoldemBot admiten tanto ganancias como pérdidas.
2. **La revisión intervino menos.** Sobre los mismos 10.000 casos de HoldemBot del segundo examen hizo 391 cambios frente a 1.810 de la primera candidata. Cerró con +507,33 BB frente a −459,00 de ACPC. La diferencia emparejada de +9,66 BB/100 tiene un IC del 95 % de −4,50 a +23,82. Perdió 21 stacks frente a 19 y tuvo 147 pérdidas de al menos 30 BB frente a 140. Frente a Final cedió 39,61 BB/100 respecto a la primera candidata en los mismos mazos.
3. **La memoria no tiene una ventaja demostrada.** El contraste con el mismo ajuste sin historial en HoldemBot dio −11,85 BB/100 para la inicial y +1,98 para la revisión. Los dos intervalos contienen cero. En la réplica, añadir historial perjudicó la media frente a Final y los dos entornos sintéticos de desarrollo. El aprendizaje de valores de acciones es un candidato más claro para la mejora observada frente a Final. La comparación no separa todos los mecanismos posibles.
4. **Las conclusiones se limitan al simulador.** Estos oponentes no representan niveles humanos. El cruce actual tampoco es comparable de forma directa con −36,81 BB/100 de [Slumbot](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/52353009957). Ningún resultado de este ensayo mide la probabilidad de ganar un torneo.

### Dónde se concentró la pérdida contra HoldemBot

El desglose por posición sugiere revisar el botón. En el primer examen la candidata inicial obtuvo −15,56 BB/100 desde el botón frente a +3,37 de ACPC. En la réplica obtuvo −35,75 frente a −13,15 de ACPC. Desde la ciega grande el signo de la diferencia cambió entre exámenes. En la réplica, la revisión marcó −7,05 en el botón y +17,19 en la ciega grande. Cada tasa por asiento se basa en 5.000 manos por examen y es descriptiva. Las posiciones no se eligieron como contraste principal.

## Primer examen

[Protocolo fijado antes del primer resultado](PROTOCOL.md). Principal contra HoldemBot y control de retroceso contra Final. La primera candidata usa dos estimadores entrenados con los grupos mezclados.

| Rival | Manos por política | Δ frente a ACPC | Δ frente a versión sin memoria |
|---|---:|---:|---:|
| HoldemBot | 10000 | −12,51 [−38,62 a 13,61] | −11,85 [−35,62 a 11,92] |
| Dolly Final | 10000 | 45,45 [20,29 a 70,61] | 0,49 [−15,70 a 16,68] |
| Estable | 5000 | 88,43 [32,70 a 144,16] | −11,90 [−39,34 a 15,54] |
| Cambiante | 5000 | 87,51 [44,50 a 130,52] | −14,11 [−38,36 a 10,14] |
| Generador reservado | 5000 | 65,97 [7,29 a 124,65] | 6,62 [−18,34 a 31,58] |

| Rival | Política | BB/100 e IC 95 % | Neto BB | Bruto ganado | Bruto perdido | Pérdidas ≥30 BB | Stacks perdidos | Cambios / decisiones |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| HoldemBot | ACPC | 5,34 [−27,88 a 38,56] | 534,34 | 28811,67 | 28277,33 | 151 | 14 | 0 / 27148 |
| HoldemBot | Inicial | −7,16 [−45,62 a 31,29] | −716,33 | 30914,33 | 31630,66 | 184 | 22 | 1747 / 26485 |
| HoldemBot | Inicial sin memoria | 4,69 [−31,14 a 40,51] | 468,66 | 32399,66 | 31931,00 | 190 | 24 | 2008 / 26459 |
| Dolly Final | ACPC | 19,86 [−4,14 a 43,86] | 1986,33 | 30425,50 | 28439,17 | 118 | 14 | 0 / 36805 |
| Dolly Final | Inicial | 65,31 [37,15 a 93,47] | 6531,12 | 39701,68 | 33170,56 | 158 | 28 | 4665 / 35292 |
| Dolly Final | Inicial sin memoria | 64,82 [39,11 a 90,53] | 6481,96 | 35884,18 | 29402,22 | 125 | 23 | 3526 / 36011 |
| Estable | ACPC | 61,34 [−2,91 a 125,59] | 3067,00 | 24332,50 | 21265,50 | 116 | 20 | 0 / 16767 |
| Estable | Inicial | 149,77 [51,85 a 247,69] | 7488,50 | 29799,50 | 22311,00 | 125 | 26 | 1579 / 16477 |
| Estable | Inicial sin memoria | 161,67 [63,40 a 259,94] | 8083,50 | 29709,50 | 21626,00 | 119 | 25 | 1450 / 16488 |
| Cambiante | ACPC | 36,10 [−21,55 a 93,75] | 1805,00 | 18808,00 | 17003,00 | 85 | 9 | 0 / 17020 |
| Cambiante | Inicial | 123,61 [55,12 a 192,10] | 6180,50 | 24598,50 | 18418,00 | 101 | 12 | 1650 / 16652 |
| Cambiante | Inicial sin memoria | 137,72 [66,33 a 209,11] | 6886,00 | 24354,00 | 17468,00 | 89 | 12 | 1502 / 16725 |
| Generador reservado | ACPC | 27,45 [−33,19 a 88,09] | 1372,50 | 19416,00 | 18043,50 | 103 | 9 | 0 / 16370 |
| Generador reservado | Inicial | 93,42 [8,34 a 178,50] | 4671,00 | 24699,50 | 20028,50 | 119 | 15 | 1325 / 16047 |
| Generador reservado | Inicial sin memoria | 86,80 [6,32 a 167,28] | 4340,00 | 25154,00 | 20814,00 | 125 | 18 | 1388 / 16081 |

## Réplica con nuevos mazos

[Protocolo de la revisión](family/PROTOCOL.md). Se mantuvo la primera candidata para comparar ambas decisiones sobre el mismo examen. Las columnas de diferencias toman como punto de partida la revisión. Los 245.000 resultados individuales de los dos exámenes corresponden a 70.000 situaciones emparejadas y 50.000 barajas distintas. En el segundo se reutilizan los tipos de rivales del primero, con semillas independientes.

| Rival | Manos por política | Δ frente a ACPC | Δ frente a versión sin memoria | Δ frente a inicial |
|---|---:|---:|---:|---:|
| HoldemBot | 10000 | 9,66 [−4,50 a 23,82] | 1,98 [−11,85 a 15,80] | 12,43 [−6,40 a 31,25] |
| Dolly Final | 10000 | 6,48 [0,42 a 12,55] | −12,13 [−23,95 a −0,32] | −39,61 [−60,38 a −18,84] |
| Estable | 5000 | 28,14 [4,84 a 51,44] | −41,44 [−69,11 a −13,77] | −75,48 [−126,97 a −23,99] |
| Cambiante | 5000 | 2,42 [−15,01 a 19,85] | −19,60 [−38,46 a −0,74] | −100,96 [−155,63 a −46,29] |
| Generador reservado | 5000 | 16,51 [−2,86 a 35,88] | −6,39 [−35,30 a 22,52] | −58,64 [−101,42 a −15,86] |

| Rival | Política | BB/100 e IC 95 % | Neto BB | Bruto ganado | Bruto perdido | Pérdidas ≥30 BB | Stacks perdidos | Cambios / decisiones |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| HoldemBot | ACPC | −4,59 [−32,95 a 23,77] | −459,00 | 29425,00 | 29884,00 | 140 | 19 | 0 / 27785 |
| HoldemBot | Inicial | −7,35 [−37,66 a 22,96] | −735,17 | 32328,83 | 33064,00 | 181 | 27 | 1810 / 27107 |
| HoldemBot | Revisión | 5,07 [−26,01 a 36,16] | 507,33 | 30751,33 | 30244,00 | 147 | 21 | 391 / 27536 |
| HoldemBot | Revisión sin memoria | 3,10 [−29,87 a 36,06] | 309,83 | 30802,83 | 30493,00 | 144 | 23 | 476 / 27467 |
| Dolly Final | ACPC | 39,03 [18,89 a 59,18] | 3903,18 | 30147,51 | 26244,33 | 110 | 6 | 0 / 36859 |
| Dolly Final | Inicial | 85,12 [60,85 a 109,40] | 8512,47 | 40180,80 | 31668,33 | 154 | 23 | 4768 / 35291 |
| Dolly Final | Revisión | 45,52 [26,04 a 64,99] | 4551,51 | 31287,84 | 26736,33 | 115 | 7 | 237 / 36718 |
| Dolly Final | Revisión sin memoria | 57,65 [36,56 a 78,73] | 5764,84 | 33629,17 | 27864,33 | 124 | 12 | 763 / 36497 |
| Estable | ACPC | 44,75 [−35,58 a 125,08] | 2237,50 | 23723,00 | 21485,50 | 116 | 20 | 0 / 17027 |
| Estable | Inicial | 148,37 [48,30 a 248,44] | 7418,50 | 29565,50 | 22147,00 | 130 | 22 | 1602 / 16748 |
| Estable | Revisión | 72,89 [−12,88 a 158,66] | 3644,50 | 25394,00 | 21749,50 | 120 | 20 | 130 / 16951 |
| Estable | Revisión sin memoria | 114,33 [23,42 a 205,24] | 5716,50 | 27512,00 | 21795,50 | 120 | 20 | 328 / 16905 |
| Cambiante | ACPC | 52,00 [−0,58 a 104,58] | 2600,00 | 19493,00 | 16893,00 | 83 | 5 | 0 / 17175 |
| Cambiante | Inicial | 155,38 [86,77 a 223,99] | 7769,00 | 25857,50 | 18088,50 | 102 | 10 | 1665 / 16806 |
| Cambiante | Revisión | 54,42 [0,51 a 108,33] | 2721,00 | 19831,00 | 17110,00 | 85 | 5 | 102 / 17111 |
| Cambiante | Revisión sin memoria | 74,02 [23,14 a 124,90] | 3701,00 | 21443,00 | 17742,00 | 91 | 7 | 304 / 17022 |
| Generador reservado | ACPC | 3,30 [−53,22 a 59,82] | 165,00 | 18871,50 | 18706,50 | 100 | 16 | 0 / 16321 |
| Generador reservado | Inicial | 78,45 [14,65 a 142,25] | 3922,50 | 23202,50 | 19280,00 | 112 | 14 | 1329 / 15960 |
| Generador reservado | Revisión | 19,81 [−40,72 a 80,34] | 990,50 | 20043,50 | 19053,00 | 104 | 18 | 135 / 16220 |
| Generador reservado | Revisión sin memoria | 26,20 [−34,86 a 87,26] | 1310,00 | 20571,00 | 19261,00 | 107 | 17 | 312 / 16157 |

## Qué se entrenó

Dolly ACPC propone una acción con sus pesos congelados. En su primera decisión del flop la candidata puede conservarla, retirarse pagando solo lo ya aportado, pasar o igualar, o subir 1,5 veces el bote después de igualar. Las alternativas se filtran por legalidad, se quitan duplicados y la nueva subida debe caber sin poner todo el stack. El modelo puede conservar un all-in original. Después de esa decisión continúa la política de ACPC.

La corrección se limita a dos asientos con 200 BB iniciales por jugador. El resto de configuraciones sigue por la ruta existente de la misma arquitectura. Cada asiento recibe sus cartas, el tablero descubierto y las acciones públicas. Las cuatro entradas adicionales son el número de manos con acciones observadas del rival y las frecuencias suavizadas de primera acción pasiva, subida en algún momento y retirada final. Se conservan hasta 48 manos con observaciones. La versión sin memoria se entrena desde cero con las otras 42 entradas.

Para cada alternativa se estima (saldo final alternativo − saldo final original) / bote después de igualar. Se usa el retorno de la mano completa. Una retirada tiene valor conocido. Cada otra continuación se juega con la misma baraja y estado inicial. Se comprueba que la entrada a la decisión coincide. Se mantienen los pesos de ACPC durante la generación. La memoria de futuras manos durante el examen corresponde a lo ocurrido bajo cada versión.

La candidata inicial usa dos estimaciones sobre mitades disjuntas con los cuatro tipos de oponentes mezclados. La revisión emplea cuatro estimaciones separadas según el entorno de entrenamiento. En cada caso se elige la acción de mayor valor mínimo, asignando cero a conservar la propuesta. Este mínimo es un criterio de decisión. Los intervalos se calculan aparte con los saldos observados en el examen.

## Tamaño y alcance

* 64.000 repartos de entrenamiento en cuatro grupos iguales. Hubo 50.182 primeras decisiones postflop, 69.301 continuaciones alternativas simuladas y 2.323 retiradas valoradas de forma exacta. Ambas versiones usan estos mismos datos.
* Por examen se usaron 25.000 mazos distintos y 35.000 manos por política. Los dos cruces principales usan cada mazo con intercambio de asientos. Los tres sintéticos usan 20 sesiones de 250 manos. El torneo completo, la subida de ciegas y las eliminaciones por acumulación de resultados quedan fuera de esta prueba.
* El IC del 95 % se obtiene con t de Student sobre 50 bloques independientes de 100 mazos y dos posiciones para cada cruce principal o sobre las 20 sesiones para cada rival sintético. La diferencia se calcula dentro de cada bloque. Son intervalos nominales. Los contrastes secundarios son exploratorios.
* Se realizaron 1.152 casos de regresión por examen, 128 por tamaño de mesa. En 1.074 casos por examen la ruta no supervisada debe reproducir la referencia. En los 78 restantes se comprueba el camino de 200 BB y dos asientos. La prueba reproduce cada caso desde un estado guardado al inicio. Se controla el saldo de fichas y la legalidad. No hay una medición de fuerza nueva para 3 a 10 jugadores.
* El programa registra un cambio cuando sustituye la acción propuesta, incluso si solo cambia la cantidad. Una pérdida grande es de al menos 30 BB y un stack perdido equivale a 200 BB. Los brutos perdidos se muestran como magnitudes positivas y las diferencias en BB/100 favorecen a la candidata cuando son positivas.

## Qué conviene investigar después

En los dos exámenes la política inicial obtiene más fichas frente a Final y asume más pérdidas grandes. La revisión exige unanimidad y reduce tanto los cambios útiles como los perjudiciales. Una prueba siguiente debería separar el efecto de variar el tamaño de la apuesta del de cambiar entre apostar y pasar. Conviene estimar ambos efectos en validación independiente, penalizar la incertidumbre con datos de entrenamiento y reservar otro rival como prueba externa. Un eventual cambio requiere un nuevo protocolo antes de examinar los saldos.

## GitHub Actions

| Etapa | Commit | GitHub Actions | Trabajos | Duración máxima por trabajo |
|---|---|---|---:|---:|
| Entrenamiento y pesos iniciales | [cc351ab84](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/cc351ab840e07a5f14e9151a98141f5329bd00a1) | [53177957895](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53177957895) | 17 | 56 s |
| Primer examen | [9bdeb88b5](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/9bdeb88b552afbb5389494bcaf3a526dd886db22) | [53178223874](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53178223874) | 40 | 89 s |
| Verificación de los 57 ZIP | [7baf792db](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/7baf792db2cbe181eb4eb0cec22d4e0d5c17689d) | [53178611417](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53178611417) | 1 | 76 s |
| Entrenamiento por grupos y réplica | [8cdaafa5c](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/8cdaafa5cbe52afde3b44536bf63202271919db8) | [53178875524](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53178875524) | 41 | 101 s |
| Verificación de los 58 ZIP y reconstrucción de los dos exámenes | [f06975fce](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/commit/f06975fce16613845e0db0f49fc978c1cabdd565) | [53179397630](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/53179397630) | 1 | 32 s |

## Código, datos y reproducción

* [Motor de decisión](../../scripts/dolly_policy.py), [generación de continuaciones](../../scripts/policy_collect.py), [ajuste](../../scripts/policy_fit.py), [asignación de las pruebas](../../scripts/policy_trial.py), [cruces externos](../../scripts/policy_other.py) y [sintéticos](../../scripts/policy_synthetic.py).
* [Regresiones](../../scripts/policy_regression.py), [estadísticas](../../scripts/policy_report.py), [verificador de archivos](../../scripts/policy_verify.py) y [recálculo desde CSV](../../scripts/policy_replay.py).
* [Ensayo inicial](summary.json), [bloques](blocks.csv), [desglose por posición y cambio](analysis.json), [archivos originales](sources.json) y [huellas de entrenamiento](fit.json).
* [Réplica](family/summary.json), [bloques](family/blocks.csv), [desglose](family/analysis.json), [archivos originales](family/sources.json) y [huellas de entrenamiento](family/fit.json).
* Los CSV paired- por rival incluyen la semilla del reparto, asiento, saldo en centésimas de BB, número de decisiones, indicador de cambio, propuesta y acción. El asiento 1 es el botón. Los códigos son −1 sin decisión, 0 retirarse, 1 pasar o igualar, 2 apostar o subir y 3 all-in. El indicador de cambio distingue dos subidas de diferentes tamaños. Los CSV no incluyen el importe exacto de cada subida postflop.
* Para recalcular saldos, colas de pérdida e intervalos con los archivos versionados, ejecutar `python scripts/policy_replay.py` en Actions con Python 3.11 y SciPy 1.17.1. Para comprobar las huellas originales mientras estén disponibles los ZIP, ejecutar `python scripts/policy_verify.py --fetch` y después el mismo comando con `--family` en directorios de trabajo separados, con los permisos de lectura de la [verificación](../../.github/workflows/dolly-policy-family-verify.yml).
* Para repetir las simulaciones, usar una rama experimental independiente, adaptar los filtros de los flujos y emplear las versiones de dependencia fijadas en ellos. La [generación](../../.github/workflows/dolly-policy-fit.yml) produce los datos para el [examen inicial](../../.github/workflows/dolly-policy-eval.yml) y el [segundo ajuste](../../.github/workflows/dolly-policy-family.yml). Sustituir el identificador de la ejecución de origen en la réplica si se regeneran los lotes. Contrastarlos con las huellas guardadas antes de generar resultados. Los dos grupos de pesos están versionados en sus respectivas carpetas.
